import automata.turing.TMConfiguration;
import automata.turing.TMSimulator;
import automata.turing.Tape;
import automata.turing.TuringMachine;
import file.XMLCodec;

import java.io.PrintStream;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;

/** Observador externo de ex9-universal, leído por JFLAP 7.1. */
public class RunBook {
    private static final PrintStream OUT = System.out;

    static String cells(Tape t) {
        return t.getContents().replace(Tape.BLANK, '_');
    }

    static void emit(String tag, String event, int micro, int left, int right, TMConfiguration c) {
        Tape[] t = c.getTapes();
        OUT.println(String.join("\t", tag, event, ""+micro, ""+left, ""+right,
                ""+c.getCurrentState().getID(), cells(t[1]), ""+t[1].getTapeHead(),
                cells(t[2]), ""+t[2].getTapeHead(), ""+t[0].getTapeHead()));
    }

    static void run(TuringMachine m, String[] line) {
        String name = line[0];
        TMSimulator sim = new TMSimulator(m);
        var initial = sim.getInitialConfigurations(new String[]{line[1],line[2],line[3]});
        CompareJflap.require(initial.length==1, "Inicio no único");
        TMConfiguration c = (TMConfiguration)initial[0];
        int views = 0, left = 0, right = 0;
        for (int micro=0; ;micro++) {
            int state = c.getCurrentState().getID();
            Tape t1 = c.getTapes()[0];
            if (state==22) left++;
            if (state==30) right++;
            if (c.isAccept()) {
                CompareJflap.require(state==33, "Salida de aceptación inesperada");
                emit(name, "A", micro, left, right, c);
                return;
            }
            if (state==0 && t1.getTapeHead()==cells(t1).indexOf('1')) {
                boolean bound = views++ == 32;
                emit(name, bound ? "LIMIT" : "V", micro, left, right, c);
                if (bound) return;
            }
            if (micro==500000) {
                emit(name, "MICRO_LIMIT", micro, left, right, c);
                return;
            }
            TMConfiguration next = CompareJflap.next(sim,c);
            if (next==null) {
                // q11 intenta reiniciar la comparación después del último registro.
                boolean end = state==11 && t1.getTapeHead()>cells(t1).lastIndexOf('0');
                emit(name, end ? "R" : "STUCK", micro, left, right, c);
                return;
            }
            c=next;
        }
    }

    public static void main(String[] args) throws Exception {
        System.setProperty("java.awt.headless","true");
        System.setOut(new PrintStream(OutputStream.nullOutputStream()));
        var m = (TuringMachine)new XMLCodec().decode(Path.of(args[0]).toFile(),new HashMap<>());
        CompareJflap.require(m!=null && m.tapes()==3 && m.getStates().length==34
                && m.getTransitions().length==83 && m.getInitialState().getID()==0
                && m.getFinalStates().length==1 && m.getFinalStates()[0].getID()==33,
                "Modelo de tres cintas inesperado");
        OUT.println("tag\tevent\tmicro\tleft\tright\tcontrol\tt2\th2\tt3\th3\th1");
        for (String line: Files.readAllLines(Path.of(args[1]))) {
            run(m, line.split("\t",-1));
        }
        CompareJflap.require(!OUT.checkError(), "Error al emitir TSV");
    }
}
