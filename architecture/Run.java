import automata.turing.*;
import file.xml.TransducerFactory;
import org.w3c.dom.*;
import javax.xml.parsers.DocumentBuilderFactory;
import java.nio.file.*;
import java.util.*;

/** Réplica sobre copias del DOM en memoria. No escribe tablas de transición. */
class Run {
    static int bound, limit;
    record Guard(int row, String reads) {
        boolean active(Tape[] tapes) {
            for (int i = 0; i < 4; i++) {
                char a = reads.charAt(i);
                if (a != '~' && tapes[i].readChar() != (a == '_' ? Tape.BLANK : a)) return false;
            }
            return true;
        }
    }

    static void inspect(TuringMachine model, String tag, String id, String input,
                        Map<String,List<Guard>> guards) {
        boolean prototype = tag.equals("trace");
        var sim = new TMSimulator(model);
        var initial = sim.getInitialConfigurations(new String[]{input, "", "", ""});
        CompareJflap.require(initial.length == 1, "Inicio ambiguo");
        var c = (TMConfiguration) initial[0];
        int step = -1;
        String previous = "";
        var activated = new TreeSet<Integer>();
        for (int micro = 0; ; micro++) {
            String name = c.getCurrentState().getName();
            Tape[] t = c.getTapes();
            boolean accept = name.equals(prototype ? "ACCEPT" : "ACEPTA");
            boolean reject = name.equals(prototype ? "REJECT" : "C6");
            CompareJflap.require(accept == c.isAccept(), "Indicador de aceptación incorrecto");
            boolean boundary = prototype ? name.equals("READY") || accept
                    : (previous.equals("B1") && name.equals("C1")) ||
                      (previous.equals("M6") && name.equals("C7"));
            if (boundary) step++;
            String phase = accept ? "A" : reject ? "R" : "step";
            // El código 00 en T3 identifica el único final del programa unario.
            if (!accept && !reject && boundary && step == bound &&
                 (prototype || !t[2].getContents().replace(String.valueOf(Tape.BLANK), "").equals("00")))
                phase = "BOUND";
            if (phase.equals("step") && micro == limit) phase = "LIMIT";
            TMConfiguration next = null;
            String data = "", state = "", moves = "";
            if (boundary || accept || reject) {
                data = Snapshot.show(t[1]);
                state = Snapshot.show(t[2]);
                if (prototype) moves = Snapshot.show(t[3]);
            }
            if (phase.equals("step")) {
                // JFLAP modifica las cintas al avanzar. Evaluar las guardas antes del paso.
                int row = -1;
                for (var g : guards.getOrDefault(name, List.of())) {
                    if (g.active(t)) {
                        CompareJflap.require(row < 0, "Guardas solapadas");
                        row = g.row;
                    }
                }
                next = CompareJflap.next(sim, c);
                if (next == null) phase = "STUCK";
                else if (row >= 0) activated.add(row);
            }
            boolean end = !phase.equals("step");
            if (boundary || end) {
                var sites = new StringJoiner(",");
                if (end) for (int site : activated) sites.add(Integer.toString(site));
                CompareJflap.OUT.println(String.join("\t", tag, id, prototype ? "trace" : "rico",
                    phase, name, Integer.toString(micro), Integer.toString(step),
                    data, state, moves, sites.toString()));
            }
            if (end) return;
            previous = name;
            c = next;
        }
    }

    static TuringMachine load(Document original, String[] edit) {
        var doc = (Document) original.cloneNode(true);
        if (edit != null) {
            var transition = (Element) doc.getElementsByTagName("transition").item(Integer.parseInt(edit[1]));
            Node field = transition.getElementsByTagName(edit[2]).item(0);
            if (edit[2].equals("write")) {
                var writes = transition.getElementsByTagName("write");
                field = null;
                for (int j = 0; j < writes.getLength(); j++) {
                    var e = (Element) writes.item(j);
                    if (e.getAttribute("tape").equals(edit[3])) field = e;
                }
            }
            CompareJflap.require(field != null && field.getTextContent().equals(edit[4]), "Sitio incorrecto");
            field.setTextContent(edit[5].equals("_") ? "" : edit[5]);
        }
        // La misma conversión de DOM que emplea XMLCodec.decode de JFLAP 7.1.
        return (TuringMachine) TransducerFactory.getTransducer(doc).fromDOM(doc);
    }

    public static void main(String[] args) throws Exception {
        var dir = Path.of(args[0]);
        var parser = DocumentBuilderFactory.newInstance().newDocumentBuilder();
        var original = parser.parse(Path.of(args[2]).toFile());
        bound = Integer.parseInt(args[3]);
        limit = Integer.parseInt(args[4]);
        var inputs = Files.readAllLines(dir.resolve("cases.tsv")).stream().skip(1)
                .map(row -> row.split("\t", -1)).toList();
        var sites = new HashMap<String,List<Guard>>();
        for (String line : Files.readAllLines(dir.resolve("guards.tsv")).stream().skip(1).toList()) {
            var f = line.split("\t");
            sites.computeIfAbsent(f[1], k -> new ArrayList<>()).add(new Guard(Integer.parseInt(f[0]), f[2]));
        }
        CompareJflap.OUT.println("variant\tid\tmode\tphase\tcontrol\tmicro\tstep\tdata\tstate\tmoves\tsites");
        if (args[5].equals("base")) {
            var local = load(parser.parse(Path.of(args[1]).toFile()), null);
            var external = load(original, null);
            for (String[] row : inputs) {
                inspect(local, "trace", row[0], row[1], Map.of());
                inspect(external, "rico", row[0], row[2], sites);
            }
        } else {
            for (String line : Files.readAllLines(dir.resolve("edits.tsv")).stream().skip(1).toList()) {
                var f = line.split("\t");
                var m = load(original, f);
                for (String[] row : inputs) inspect(m, f[0], row[0], row[2], Map.of());
            }
        }
        CompareJflap.require(!CompareJflap.OUT.checkError(), "Error de salida");
    }
}
