import automata.Configuration;
import automata.turing.TMConfiguration;
import automata.turing.TMSimulator;
import automata.turing.Tape;
import automata.turing.TuringMachine;
import file.XMLCodec;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.StringJoiner;

/** Lector de configuraciones de la MTU en JFLAP 7.1. Requiere Java 21. */
public class TraceJflap {
    // Un paso lógico puede requerir varios pasos físicos cuando se compilan bloques.
    static final int MAX_STEPS = Integer.getInteger("mtu.steps", 20);
    static final int MAX_MICRO = Integer.getInteger("mtu.micro", 100_000);

    static void check(boolean ok, String message) {
        if (!ok) throw new IllegalStateException(message);
    }

    // Comparamos incluso la posición física de la cabeza sobre cintas vacías.
    static boolean identical(TMConfiguration a, TMConfiguration b) {
        if (a.getCurrentState() != b.getCurrentState()) return false;
        Tape[] x = a.getTapes(), y = b.getTapes();
        for (int i = 0; i < x.length; i++) {
            if (x[i].getTapeHead() != y[i].getTapeHead() ||
                !x[i].getContents().equals(y[i].getContents())) return false;
        }
        return true;
    }

    static TMConfiguration advance(TMSimulator simulator, TMConfiguration current) {
        TMConfiguration next = null;
        for (Configuration candidate : simulator.stepConfiguration(current)) {
            TMConfiguration c = (TMConfiguration) candidate;
            // JFLAP puede repetir el sucesor y devolver la configuración anterior detenida.
            if (c.isHalted()) continue;
            check(next == null || identical(next, c), "Dos sucesores distintos");
            next = c;
        }
        check(next != null, "Atasco en " + current.getCurrentState().getName());
        return next;
    }

    static String bits(Tape tape) {
        String text = tape.getContents();
        int first = 0, end = text.length();
        while (first < end && text.charAt(first) == Tape.BLANK) first++;
        while (end > first && text.charAt(end - 1) == Tape.BLANK) end--;
        String value = text.substring(first, end);
        check(value.matches("[01]+") && tape.getTapeHead() == first, "Estado o cabeza de T3 incorrectos");
        return value;
    }

    static String moves(Tape tape) {
        String text = tape.getContents();
        int cursor = tape.getTapeHead();
        String trace = text.substring(0, cursor);
        check(trace.matches("[LRS]*") && text.substring(cursor).chars().allMatch(c -> c == Tape.BLANK),
              "Traza o cabeza de T4 incorrectas");
        return trace;
    }

    static String data(String contents, int origin) {
        var cells = new StringJoiner(",");
        for (int i = 0; i < contents.length(); i++) {
            char c = contents.charAt(i);
            if (c == Tape.BLANK) continue;
            check("01X".indexOf(c) >= 0, "Símbolo inesperado en T2");
            cells.add((i - origin) + ":" + c);
        }
        return cells.toString();
    }

    static void run(TuringMachine machine, String id, String input) {
        var simulator = new TMSimulator(machine);
        var initial = simulator.getInitialConfigurations(new String[]{input, "", "", ""});
        check(initial.length == 1, "Configuración inicial ambigua");
        var current = (TMConfiguration) initial[0];
        int origin = 0;
        String previous = null;
        for (int micro = 0; ; micro++) {
            String phase = current.getCurrentState().getName();
            Tape[] tapes = current.getTapes();
            int cursor = tapes[1].getTapeHead();
            String contents = tapes[1].getContents();
            check(current.isAccept() == phase.equals("ACCEPT"), "Estado final incoherente");
            if (phase.equals("READY") || phase.equals("ACCEPT") || phase.equals("REJECT")) {
                String state = bits(tapes[2]), trace = moves(tapes[3]);
                if (previous == null) {
                    check(trace.isEmpty(), "Traza inicial no vacía");
                    origin = cursor;
                } else {
                    check(trace.startsWith(previous) && trace.length() == previous.length()
                          + (phase.equals("REJECT") ? 0 : 1), "Secuencia de pasos incoherente");
                }
                previous = trace;
                int head = trace.chars().map(c -> c == 'L' ? -1 : c == 'R' ? 1 : 0).sum();
                check(head == cursor - origin, "Desplazamiento de T2 distinto de T4");
                System.out.printf("%s\t%d\t%s\t%s\t%d\t%s\t%s\t%d%n",
                        id, trace.length(), phase, state, head, data(contents, origin), trace, micro);
                if (!phase.equals("READY") || trace.length() == MAX_STEPS) return;
            }
            check(micro < MAX_MICRO, "Límite de micropasos agotado");
            current = advance(simulator, current);
            // Al cruzar el extremo izquierdo, Tape inserta un blanco al inicio y
            // devuelve índice cero. El origen debe desplazarse con el resto de celdas.
            Tape next = current.getTapes()[1];
            if (cursor == 0 && next.getTapeHead() == 0 &&
                    next.getContents().length() > contents.length()) origin++;
        }
    }

    static void batch(Path model, Path cases, String prefix) throws Exception {
        var machine = (TuringMachine) new XMLCodec().decode(model.toFile(), new HashMap<>());
        check(machine != null && machine.tapes() == 4, "El modelo debe tener cuatro cintas");
        try (var reader = Files.newBufferedReader(cases)) {
            String header = reader.readLine();
            check("id\tinput".equals(header) || "\ufeffid\tinput".equals(header), "Cabecera TSV incorrecta");
            var ids = new HashSet<String>();
            String line;
            while ((line = reader.readLine()) != null) {
                String[] fields = line.split("\t", -1);
                check(fields.length == 2 && !fields[0].isBlank() && ids.add(fields[0]),
                      "Fila TSV inválida o identificador repetido");
                try {
                    run(machine, prefix + fields[0], fields[1]);
                } catch (RuntimeException ex) {
                    throw new IllegalStateException("Caso " + prefix + fields[0] + ": " + ex.getMessage(), ex);
                }
            }
            check(!ids.isEmpty(), "TSV sin casos");
            check(!System.out.checkError(), "Error al escribir el TSV");
        }
    }

    public static void main(String[] args) throws Exception {
        check(MAX_STEPS > 0 && MAX_MICRO > 0, "Las cotas deben ser positivas");
        if (args.length != 2) throw new IllegalArgumentException("Uso: TraceJflap.java modelo.jff casos.tsv");
        System.setProperty("java.awt.headless", "true");
        System.out.println("id\tstep\tphase\tstate\thead\tdata\ttrace\tmicro");
        var model = Path.of(args[0]);
        if (!Files.isDirectory(model)) {
            batch(model, Path.of(args[1]), "");
        } else {
            try (var stream = Files.list(model)) {
                for (Path file : stream.filter(p -> p.toString().endsWith(".jff")).sorted().toList()) {
                    batch(file, Path.of(args[1]), file.getFileName().toString().replace(".jff", "") + "/");
                }
            }
        }
    }
}
