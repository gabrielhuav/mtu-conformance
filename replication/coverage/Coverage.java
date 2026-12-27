import automata.turing.*;
import file.XMLCodec;
import java.nio.file.*;
import java.util.*;

/** Observa solamente el recorrido limpio. Cada bifurcación dura un micropaso. */
public class Coverage {
    static TuringMachine load(Path path) throws Exception {
        var m = (TuringMachine) new XMLCodec().decode(path.toFile(), new HashMap<>());
        TraceJflap.check(m != null && m.tapes() == 4, "XML no válido");
        return m;
    }

    record Target(String name, String guard, TuringMachine model, TMSimulator simulator) {
        boolean matches(Tape[] tapes) {
            for (int i = 0; i < 4; i++) {
                char wanted = guard.charAt(i);
                if (wanted == '~') continue;
                if (tapes[i].readChar() != (wanted == '_' ? Tape.BLANK : wanted)) return false;
            }
            return true;
        }

        TMConfiguration branch(TMConfiguration before) {
            // Las referencias a estados son distintas en cada modelo. Se comparan por ID.
            var state = model.getStateWithID(before.getCurrentState().getID());
            Tape[] copy = Arrays.stream(before.getTapes()).map(Tape::new).toArray(Tape[]::new);
            var fork = new TMConfiguration(state, null, copy, new AcceptanceFilter[0]);
            return TraceJflap.advance(simulator, fork);
        }

        static String difference(TMConfiguration changed, TMConfiguration clean) {
            var fields = new StringJoiner(",");
            if (changed.getCurrentState().getID() != clean.getCurrentState().getID()) fields.add("q");
            for (int i = 0; i < 4; i++) {
                Tape a = changed.getTapes()[i], b = clean.getTapes()[i];
                if (!a.getContents().equals(b.getContents())) fields.add("T" + (i+1));
                if (a.getTapeHead() != b.getTapeHead()) fields.add("H" + (i+1));
            }
            return fields.toString();
        }
    }

    static class Visit {
        int hits, first;
        String delta = "";
    }

    public static void main(String[] args) throws Exception {
        var clean = load(Path.of(args[0]));
        var dir = Path.of(args[1]);
        var targets = new LinkedHashMap<Integer, List<Target>>();
        for (String row : Files.readAllLines(dir.resolve("guards.tsv")).stream().skip(1).toList()) {
            String[] f = row.split("\t");
            var m = load(dir.resolve("variants").resolve(f[0] + ".jff"));
            targets.computeIfAbsent(Integer.valueOf(f[1]), k -> new ArrayList<>())
                   .add(new Target(f[0], f[2], m, new TMSimulator(m)));
        }
        System.out.println("case\tvariant\thits\tfirst_micro\tdelta\tmicro\tend");
        for (String row : Files.readAllLines(dir.resolve("cases.tsv")).stream().skip(1).toList()) {
            String[] f = row.split("\t");
            var sim = new TMSimulator(clean);
            var initial = sim.getInitialConfigurations(new String[]{f[1], "", "", ""});
            TraceJflap.check(initial.length == 1, "Inicio ambiguo");
            var current = (TMConfiguration) initial[0];
            var visits = new TreeMap<String, Visit>();
            for (var group : targets.values()) for (Target t : group) visits.put(t.name, new Visit());
            int micro = 0;
            String phase;
            while (true) {
                phase = current.getCurrentState().getName();
                if (phase.equals("ACCEPT") || phase.equals("REJECT") ||
                    (phase.equals("READY") && TraceJflap.moves(current.getTapes()[3]).length() == TraceJflap.MAX_STEPS))
                    break;
                TraceJflap.check(++micro <= TraceJflap.MAX_MICRO, "Cota física");
                // JFLAP modifica en sitio las cintas. Se bifurca antes de avanzar.
                var forks = new HashMap<Visit, TMConfiguration>();
                String matched = null;
                for (Target t : targets.getOrDefault(current.getCurrentState().getID(), List.of())) {
                    if (!t.matches(current.getTapes())) continue;
                    TraceJflap.check(matched == null || matched.equals(t.guard), "Guardas solapadas");
                    matched = t.guard;
                    var v = visits.get(t.name);
                    if (++v.hits == 1) {
                        v.first = micro;
                        forks.put(v, t.branch(current));
                    }
                }
                var next = TraceJflap.advance(sim, current);
                forks.forEach((v, changed) -> v.delta = Target.difference(changed, next));
                current = next;
            }
            for (var e : visits.entrySet()) {
                Visit v = e.getValue();
                System.out.printf("%s\t%s\t%d\t%d\t%s\t%d\t%s%n", f[0], e.getKey(),
                                  v.hits, v.first, v.delta, micro, phase);
            }
        }
        TraceJflap.check(!System.out.checkError(), "No se pudo escribir la salida");
    }
}
