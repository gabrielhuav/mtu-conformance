import automata.Configuration;
import automata.turing.TMConfiguration;
import automata.turing.TMSimulator;
import automata.turing.Tape;
import automata.turing.TuringMachine;
import file.XMLCodec;

import java.io.OutputStream;
import java.io.PrintStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;

/** Lote no interactivo. Una llamada efectiva a stepConfiguration por micropaso. */
public class CompareJflap {
    static final int BUDGET = 500_000;
    static final PrintStream OUT = System.out;

    static void require(boolean ok, String message) {
        if (!ok) throw new IllegalStateException(message);
    }

    static boolean same(TMConfiguration a, TMConfiguration b) {
        if (a.getCurrentState() != b.getCurrentState()) return false;
        Tape[] x = a.getTapes(), y = b.getTapes();
        for (int i = 0; i < x.length; i++) {
            if (x[i].getTapeHead() != y[i].getTapeHead() ||
                !x[i].getContents().equals(y[i].getContents())) return false;
        }
        return true;
    }

    static TMConfiguration next(TMSimulator simulator, TMConfiguration now) {
        TMConfiguration one = null;
        for (Configuration candidate : simulator.stepConfiguration(now)) {
            var other = (TMConfiguration) candidate;
            if (other.isHalted()) continue;
            require(one == null || same(one, other), "Sucesores diferentes");
            one = other;
        }
        return one;
    }

    static void run(String id, String mode, TuringMachine m, String input) {
        boolean cs = mode.equals("cs154"), direct = mode.equals("direct");
        require(m.tapes() == (cs || direct ? 1 : 4), "Número de cintas incorrecto");
        var sim = new TMSimulator(m);
        String[] tapes = m.tapes() == 1 ? new String[]{input} : new String[]{input, "", "", ""};
        var first = sim.getInitialConfigurations(tapes);
        require(first.length == 1, "Inicio ambiguo");
        var c = (TMConfiguration) first[0];
        int steps = 0, micro = 0;
        String verdict;
        while (true) {
            var state = c.getCurrentState();
            boolean top = state.getAutomaton() == m;
            String name = state.getName();
            int number = state.getID();
            // El modelo CS 154 tiene DOS bloques finales. Un final interno de
            // subrutina no decide la ejecución del programa principal.
            if (cs && top && (number == 5 || number == 8)) {
                char output = c.getTapes()[0].readChar();
                require(c.isAccept() && output == (number == 5 ? 'A' : 'R'),
                        "El bloque de CS 154 y el símbolo de salida no concuerdan");
                verdict = String.valueOf(output);
                break;
            }
            if (!cs && c.isAccept()) {
                require(direct || name.equals(mode.equals("trace") ? "ACCEPT" : "ACEPTA"),
                        "Final positivo inesperado");
                verdict = "A";
                break;
            }
            if (micro == BUDGET) {
                verdict = "LIMIT";
                break;
            }
            TMConfiguration successor = next(sim, c);
            if (successor == null) {
                boolean reject = direct || (mode.equals("trace") && name.equals("REJECT"))
                                        || (mode.equals("rico") && name.equals("C6"));
                verdict = reject ? "R" : "STUCK";
                break;
            }
            if (direct || (cs && top && number == 6) || (mode.equals("trace") && name.equals("MOVE"))
                       || (mode.equals("rico") && name.equals("M1"))) steps++;
            micro++;
            c = successor;
        }
        OUT.println(String.join("\t", id, verdict, String.valueOf(steps), String.valueOf(micro),
                               String.valueOf(c.getCurrentState().getID())));
    }

    public static void main(String[] args) throws Exception {
        System.setProperty("java.awt.headless", "true");
        // El simulador de bloques de JFLAP 7.1 imprime mensajes al entrar en un bloque.
        System.setOut(new PrintStream(OutputStream.nullOutputStream()));
        var machines = new HashMap<String,TuringMachine>();
        try (var in = Files.newBufferedReader(Path.of(args[0]))) {
            OUT.println("id\tverdict\tsteps\tmicro\tlast_id");
            require("id\tmode\tmodel\tinput".equals(in.readLine()), "Cabecera incorrecta");
            String line;
            while ((line = in.readLine()) != null) {
                String[] fields = line.split("\t", -1);
                require(fields.length == 4, "Fila incorrecta");
                var machine = machines.computeIfAbsent(fields[2], key ->
                    (TuringMachine)new XMLCodec().decode(Path.of(key).toFile(), new HashMap<>()));
                try {
                    run(fields[0], fields[1], machine, fields[3]);
                } catch (RuntimeException ex) {
                    throw new IllegalStateException("Caso " + fields[0], ex);
                }
            }
        }
        require(!OUT.checkError(), "Error de salida");
    }
}
