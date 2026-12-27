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

/** Obtiene configuraciones crudas en fronteras observables de cada JFF. */
class Snapshot {
    static String show(Tape t) {
        return t.getTapeHead() + ":" + t.getContents().replace(Tape.BLANK, '_');
    }

    static void inspect(TuringMachine m, String mode, String id, String input) {
        boolean cs = mode.equals("cs154");
        String[] inputs = cs ? new String[]{input} : new String[]{input, "", "", ""};
        var sim = new TMSimulator(m);
        var c = (TMConfiguration) sim.getInitialConfigurations(inputs)[0];
        String previous = "";
        for (int i = 0; i <= CompareJflap.BUDGET; i++) {
            var q = c.getCurrentState();
            boolean top = q.getAutomaton() == m;
            String name = q.getName();
            boolean end = switch (mode) {
                case "trace" -> name.equals("ACCEPT") || name.equals("REJECT");
                case "rico" -> name.equals("ACEPTA") || name.equals("C6");
                case "cs154" -> top && (q.getID() == 5 || q.getID() == 8);
                default -> throw new IllegalArgumentException(mode);
            };
            boolean boundary = switch (mode) {
                case "trace" -> name.equals("READY") || name.equals("ACCEPT");
                case "rico" -> (name.equals("C1") && previous.equals("B1"))
                            || (name.equals("C7") && previous.equals("M6"));
                case "cs154" -> top && q.getID() == 13;
                default -> false;
            };
            if (boundary || end) {
                Tape[] t = c.getTapes();
                String phase = !end ? "step" : (cs ? (q.getID() == 5 ? "A" : "R")
                                                   : (c.isAccept() ? "A" : "R"));
                if (cs && end)
                    CompareJflap.require(t[0].readChar() == phase.charAt(0), "Salida incorrecta " + id);
                CompareJflap.OUT.println(String.join("\t", id, mode, phase, String.valueOf(i),
                    show(t[cs ? 0 : 1]), cs ? "" : show(t[2]), mode.equals("trace") ? show(t[3]) : ""));
            }
            if (end) return;
            previous = name;
            c = CompareJflap.next(sim, c);
            CompareJflap.require(c != null, "Atasco en " + id + " " + mode);
        }
        throw new IllegalStateException("Límite en " + id + " " + mode);
    }

    public static void main(String[] args) throws Exception {
        CompareJflap.OUT.println("id\tmode\tphase\tmicro\tdata\tstate\tmoves");
        System.setOut(new PrintStream(OutputStream.nullOutputStream()));
        var machines = new HashMap<String,TuringMachine>();
        try (var in = Files.newBufferedReader(Path.of(args[0]))) {
            String line;
            while ((line = in.readLine()) != null) {
                String[] f = line.split("\t", -1);
                var m = machines.computeIfAbsent(f[1], k ->
                        (TuringMachine)new XMLCodec().decode(Path.of(f[2]).toFile(), new HashMap<>()));
                inspect(m, f[1], f[0], f[3]);
            }
        }
        CompareJflap.require(!CompareJflap.OUT.checkError(), "Error de salida");
    }
}
