import automata.turing.*;
import javax.xml.parsers.DocumentBuilderFactory;
import java.nio.file.*;
import java.util.*;

/** Compare the exposed terminal buffers in memory. Never print their contents. */
class Physical {
    record End(int id, String name, int micro, int step, String[] tapes, int[] heads) {}

    static End run(TuringMachine model, String word, String control, int expectedMicro, int expectedStep) {
        var sim = new TMSimulator(model);
        var initial = sim.getInitialConfigurations(new String[]{word, "", "", ""});
        CompareJflap.require(initial.length == 1, "Initial configurations");
        var c = (TMConfiguration) initial[0];
        int step = -1;
        String previous = "";
        for (int micro = 0; micro <= expectedMicro; micro++) {
            var state = c.getCurrentState();
            String name = state.getName();
            if ((previous.equals("B1") && name.equals("C1")) ||
                (previous.equals("M6") && name.equals("C7"))) step++;
            CompareJflap.require(c.isAccept() == name.equals("ACEPTA"), "Acceptance");
            if (name.equals("ACEPTA") || name.equals("C6")) {
                CompareJflap.require(control.equals(name) && step == expectedStep &&
                                     micro == expectedMicro, "Endpoint changed");
                Tape[] t = c.getTapes();
                CompareJflap.require(t.length == 4, "Tape count");
                return new End(state.getID(), name, micro, step,
                               Arrays.stream(t).map(Tape::getContents).toArray(String[]::new),
                               Arrays.stream(t).mapToInt(Tape::getTapeHead).toArray());
            }
            previous = name;
            c = CompareJflap.next(sim, c);
            CompareJflap.require(c != null, "Unexpected stall");
        }
        throw new IllegalStateException("No endpoint at observed budget");
    }

    static void compare(String variant, String key, End base, End edited) {
        var flags = new StringJoiner("\t").add(variant).add(key);
        flags.add(base.id == edited.id && base.name.equals(edited.name) ? "1" : "0");
        flags.add(base.step == edited.step ? "1" : "0");
        flags.add(base.micro == edited.micro ? "1" : "0");
        for (int i = 0; i < 4; i++) {
            flags.add(base.tapes[i].equals(edited.tapes[i]) ? "1" : "0");
            flags.add(base.heads[i] == edited.heads[i] ? "1" : "0");
        }
        CompareJflap.OUT.println(flags);
    }

    public static void main(String[] args) throws Exception {
        var dir = Path.of(args[0]);
        var parser = DocumentBuilderFactory.newInstance().newDocumentBuilder();
        var xml = parser.parse(Path.of(args[1]).toFile());
        var original = Run.load(xml, null);
        var edits = new HashMap<String,String[]>();
        var words = new HashMap<String,String>();
        var clean = new HashMap<String,End>();
        for (var line : Files.readAllLines(dir.resolve("edits.tsv")).stream().skip(1).toList()) {
            var e = line.split("\t", -1);
            edits.put(e[0], e);
        }
        for (var line : Files.readAllLines(dir.resolve("cases.tsv")).stream().skip(1).toList()) {
            var c = line.split("\t", -1);
            words.put(c[0], c[2]);
        }
        String previous = "";
        TuringMachine edited = null;
        CompareJflap.OUT.println("variant\tcase\tcontrol\tsteps\tmicro\tT1\th1\tT2\th2\tT3\th3\tT4\th4");
        for (var line : Files.readAllLines(dir.resolve("selected.tsv")).stream().skip(1).toList()) {
            var row = line.split("\t");
            String variant = row[0], key = row[1], control = row[2];
            if (!variant.equals(previous)) {
                edited = Run.load(xml, Objects.requireNonNull(edits.get(variant)));
                previous = variant;
            }
            var word = words.get(key);
            var base = clean.computeIfAbsent(key, k -> run(original, word, control,
                            Integer.parseInt(row[3]), Integer.parseInt(row[4])));
            var result = run(edited, word, control, Integer.parseInt(row[5]), Integer.parseInt(row[6]));
            compare(variant, key, base, result);
        }
        CompareJflap.require(!CompareJflap.OUT.checkError(), "Write error");
    }
}
