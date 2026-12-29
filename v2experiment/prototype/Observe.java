import automata.turing.TMConfiguration;
import automata.turing.TMSimulator;
import automata.turing.Tape;
import automata.turing.TuringMachine;
import java.io.IOException;
import java.io.BufferedWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/** Run JFLAP 7.1. Emit every valid view and one closing record per attempted case. */
public class Observe extends TraceJflap {
    private static class Run {
        int steps, micro, checked, disagreements;
        String phase = "INIT", status = "ERROR", incident = "";

        void execute(TuringMachine model, String input, BufferedWriter log) throws IOException {
            var sim = new TMSimulator(model);
            var init = sim.getInitialConfigurations(new String[]{input, "", "", ""});
            check(init.length == 1, "Ambiguous initial configuration");
            var current = (TMConfiguration) init[0];
            int origin = 0;
            String previous = null;
            while (true) {
                phase = current.getCurrentState().getName();
                Tape[] tapes = current.getTapes();
                int cursor = tapes[1].getTapeHead();
                String contents = tapes[1].getContents();
                status = "INVALID";
                check(current.isAccept() == phase.equals("ACCEPT"), "Inconsistent final state");
                if (phase.equals("READY") || phase.equals("ACCEPT") || phase.equals("REJECT")) {
                    String state = bits(tapes[2]), trace = moves(tapes[3]);
                    checked++;
                    if (trace.length() != steps) disagreements++;
                    check(disagreements == 0, "MOVE count disagrees with T4");
                    if (previous == null) {
                        check(trace.isEmpty() && steps == 0, "Nonempty history at load");
                        origin = cursor;
                    } else {
                        check(trace.startsWith(previous) && trace.length() == previous.length()
                              + (phase.equals("REJECT") ? 0 : 1), "Inconsistent history prefix");
                    }
                    previous = trace;
                    int head = cursor - origin;
                    check(head == trace.chars().map(c -> c == 'L' ? -1 : c == 'R' ? 1 : 0).sum(),
                          "Physical head disagrees with T4");
                    log.write("V\t" + steps + "\t" + phase + "\t" + state + "\t" + head
                              + "\t" + data(contents, origin) + "\t" + trace + "\t" + micro + "\n");
                    if (!phase.equals("READY") || steps == MAX_STEPS) {
                        status = phase.equals("READY") ? "BOUND" : phase.equals("ACCEPT") ? "A" : "R";
                        return;
                    }
                }
                if (micro == MAX_MICRO) {
                    status = "LIMIT";
                    incident = "Microstep limit reached";
                    return;
                }
                status = "ERROR";
                current = advance(sim, current);
                micro++;
                // Only an actual transition out of MOVE increments this counter.
                // The history tape is neither the source of the index nor the stopping rule.
                if (phase.equals("MOVE")) steps++;
                Tape next = current.getTapes()[1];
                if (cursor == 0 && next.getTapeHead() == 0 &&
                        next.getContents().length() > contents.length()) origin++;
            }
        }
    }

    static String note(Exception error) {
        return error.toString().replace('\t', ' ').replace('\r', ' ').replace('\n', ' ');
    }

    static void batch(Path path, String name, List<String> cases, BufferedWriter log) throws IOException {
        TuringMachine model = null;
        String loadError = "";
        try {
            model = Coverage.load(path);
        } catch (Exception ex) {
            loadError = note(ex);
        }
        for (String row : cases) {
            String[] pair = row.split("\t", -1);
            var r = new Run();
            if (model == null) {
                r.incident = loadError;
            } else {
                try {
                    r.execute(model, pair[1], log);
                } catch (RuntimeException ex) {
                    r.incident = note(ex);
                    if (String.valueOf(ex.getMessage()).startsWith("Atasco en ")) r.status = "STUCK";
                }
            }
            log.write("R\t" + name + "\t" + pair[0] + "\t" + r.status + "\t" + r.steps + "\t"
                    + r.micro + "\t" + r.phase + "\t" + r.checked + "\t" + r.disagreements
                    + "\t" + r.incident + "\n");
            log.flush();
        }
    }

    public static void main(String[] args) throws Exception {
        check(MAX_STEPS > 0 && MAX_MICRO > 0 && args.length == 3, "Invalid bounds or arguments");
        Path model = Path.of(args[0]);
        var cases = Files.readAllLines(Path.of(args[1]));
        check("id\tinput".equals(cases.remove(0)) && !cases.isEmpty(), "Invalid input manifest");
        try (var log = Files.newBufferedWriter(Path.of(args[2]))) {
            if (Files.isDirectory(model)) {
                try (var files = Files.list(model)) {
                    for (var f : files.filter(p -> p.toString().endsWith(".jff")).sorted().toList()) {
                        String name = f.getFileName().toString().replace(".jff", "");
                        batch(f, name, cases, log);
                    }
                }
            } else {
                batch(model, "clean", cases, log);
            }
        }
    }
}
