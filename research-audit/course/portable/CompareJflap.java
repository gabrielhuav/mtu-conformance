import automata.Configuration;
import automata.turing.TMConfiguration;
import automata.turing.TMSimulator;
import automata.turing.Tape;
import automata.turing.TuringMachine;
import file.XMLCodec;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;

/** Course-only direct and prototype runner. No third-party machines are embedded. */
public class CompareJflap {
    static void require(boolean ok, String message) {
        if (!ok) throw new IllegalStateException(message);
    }

    static boolean same(TMConfiguration a, TMConfiguration b) {
        if (a.getCurrentState() != b.getCurrentState()) return false;
        Tape[] x = a.getTapes(), y = b.getTapes();
        for (int i=0; i<x.length; i++) {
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
            require(one == null || same(one, other), "Different successors");
            one = other;
        }
        return one;
    }

    static void run(String id, String mode, TuringMachine m, String input) {
        boolean direct = mode.equals("direct");
        require(direct || mode.equals("trace"), "Unknown mode");
        require(m.tapes() == (direct ? 1 : 4), "Wrong tape count");
        var sim = new TMSimulator(m);
        String[] tapes = direct ? new String[]{input} : new String[]{input, "", "", ""};
        var first = sim.getInitialConfigurations(tapes);
        require(first.length == 1, "Ambiguous start");
        var c = (TMConfiguration) first[0];
        int steps = 0, micro = 0;
        while (true) {
            String name = c.getCurrentState().getName();
            if (c.isAccept()) {
                require(direct || name.equals("ACCEPT"), "Unexpected positive halt");
                break;
            }
            require(micro < 500000, "Physical step limit");
            TMConfiguration successor = next(sim, c);
            if (successor == null) {
                require(direct || name.equals("REJECT"), "Unexpected negative halt");
                break;
            }
            if (direct || name.equals("MOVE")) steps++;
            micro++;
            c = successor;
        }
        System.out.println(String.join("\t", id, c.isAccept() ? "A" : "R",
            String.valueOf(steps), String.valueOf(micro), String.valueOf(c.getCurrentState().getID())));
    }

    public static void main(String[] args) throws Exception {
        var machines = new HashMap<String,TuringMachine>();
        try (var in = Files.newBufferedReader(Path.of(args[0]))) {
            System.out.println("id\tverdict\tsteps\tmicro\tlast_id");
            require("id\tmode\tmodel\tinput".equals(in.readLine()), "Invalid header");
            String line;
            while ((line = in.readLine()) != null) {
                String[] fields = line.split("\t", -1);
                require(fields.length == 4, "Invalid row");
                var machine = machines.computeIfAbsent(fields[2], key ->
                    (TuringMachine)new XMLCodec().decode(Path.of(key).toFile(), new HashMap<>()));
                run(fields[0], fields[1], machine, fields[3]);
            }
        }
        require(!System.out.checkError(), "Output error");
    }
}
