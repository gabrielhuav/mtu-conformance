import automata.turing.*;
import javax.xml.parsers.DocumentBuilderFactory;
import org.w3c.dom.*;
import java.nio.file.*;
import java.util.*;
import java.io.*;

/** Paired real JFLAP runs. Use the XML guards to label, never to execute, steps. */
class Contact {
    static void check(boolean ok) {
        if (!ok) throw new IllegalStateException("Replay mismatch");
    }
    record Arc(Run.Guard guard, String to, int move2, char write2) {}
    static Map<String,List<Arc>> arcs = new HashMap<>();

    static String field(Element e, String name, int tape) {
        var nodes = e.getElementsByTagName(name);
        for (int j=0; j<nodes.getLength(); j++) {
            var node = (Element) nodes.item(j);
            if (node.getAttribute("tape").equals(""+tape))
                return node.getTextContent().isEmpty() ? "_" : node.getTextContent();
        }
        throw new IllegalArgumentException(name);
    }

    static void index(Document xml) {
        var names = new HashMap<String,String>();
        var states = xml.getElementsByTagName("state");
        for (int i=0; i<states.getLength(); i++) {
            var s = (Element) states.item(i);
            names.put(s.getAttribute("id"), s.getAttribute("name"));
        }
        var nodes = xml.getElementsByTagName("transition");
        for (int i=0; i<nodes.getLength(); i++) {
            var e = (Element) nodes.item(i);
            String from = names.get(e.getElementsByTagName("from").item(0).getTextContent());
            String to = names.get(e.getElementsByTagName("to").item(0).getTextContent());
            String reads = "";
            for (int j=1; j<=4; j++) reads += field(e,"read",j);
            int move = "LSR".indexOf(field(e,"move",2))-1;
            check(move>=-1);
            arcs.computeIfAbsent(from,k->new ArrayList<>()).add(
                new Arc(new Run.Guard(i,reads),to,move,field(e,"write",2).charAt(0)));
        }
    }

    static class Track {
        TMSimulator sim;
        TMConfiguration c;
        int origin = 0;
        Track(TuringMachine m,String word) {
            sim = new TMSimulator(m);
            var initial = sim.getInitialConfigurations(new String[]{word,"","",""});
            check(initial.length==1);
            c = (TMConfiguration) initial[0];
        }
        int step(boolean edited) {
            var t = c.getTapes();
            Arc found = null;
            for (Arc a:arcs.get(c.getCurrentState().getName())) if (a.guard.active(t)) {
                check(found==null);
                found = a;
            }
            int row = Objects.requireNonNull(found).guard.row();
            int h = t[1].getTapeHead(), head4 = t[3].getTapeHead();
            c = CompareJflap.next(sim,c);
            check(c!=null && c.getCurrentState().getName().equals(found.to));
            var next = c.getTapes()[1];
            int pad = next.getTapeHead()-h-found.move2;
            check(pad==Math.max(0,-h-found.move2));
            // A left move from index zero prepends one blank to the JFLAP buffer.
            // The signed coordinate of the head is its array index minus this total.
            origin += pad;
            if (row==54) check(c.getTapes()[3].getContents().charAt(head4)=='x');
            if (row==95 || row==45 || row==47 || row==63 || row==67 || row==72) {
                char expected = (row==95 && edited) ? '_' : found.write2;
                check(next.getContents().charAt(h+pad)==(expected=='_' ? Tape.BLANK : expected));
            }
            return row;
        }
    }

    static void replay(String id,String word,TuringMachine base,TuringMachine edit,PrintWriter out) {
        Track a = new Track(base,word), b = new Track(edit,word);
        int n = -1, site = 0;
        Integer omitted = null;
        for (int micro=1;micro<=100000;micro++) {
            int h = b.c.getTapes()[1].getTapeHead(), x = h-b.origin;
            int t4 = b.c.getTapes()[3].getTapeHead();
            int ra = a.step(false), rb = b.step(true);
            check(a.c.getCurrentState().getID()==b.c.getCurrentState().getID());
            check(a.origin==b.origin && a.c.isAccept()==b.c.isAccept());
            boolean boundary = rb==20 || rb==101;
            if (boundary) n++;
            if (rb==95) {
                check(omitted==null);
                omitted = x;
                site++;
            } else if (omitted!=null && x==omitted) {
                // Every contact with the omitted position before reconvergence.
                check((ra==112 && rb==110) || (ra==47 && rb==45));
                if (rb==45) omitted=null;
            } else check(ra==rb);
            boolean exit = b.c.isAccept();
            boolean contact = site>0 && switch(rb) {
                case 95,110,45,54,63,67,72 -> true;
                default -> false;
            };
            if (!boundary && !exit && !contact && ra==rb) continue;
            var ta = a.c.getTapes();
            var tb = b.c.getTapes();
            for(int i=0;i<4;i++){
                check(ta[i].getTapeHead()==tb[i].getTapeHead());
                if(i!=1) check(ta[i].getContents().equals(tb[i].getContents()));
            }
            String clean = Snapshot.show(ta[1]), altered = Snapshot.show(tb[1]);
            check(clean.equals(altered)==(omitted==null));
            String q = b.c.getCurrentState().getName();
            boolean literal = id.equals("bb3_0120") || boundary || exit;
            out.println(String.join("\t",id,""+n,""+micro,q,""+ra,""+rb,""+h,""+x,""+t4,
                clean.equals(altered) ? "1" : "0",literal ? clean : "",literal ? altered : "",
                boundary || exit ? Snapshot.show(ta[2]) : ""));
            if (exit) {
                check(q.equals("ACEPTA"));
                return;
            }
        }
        throw new IllegalStateException("Budget "+id);
    }

    public static void main(String[] args) throws Exception {
        var xml = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(Path.of(args[0]).toFile());
        index(xml);
        var a = Run.load(xml,null);
        var b = Run.load(xml,new String[]{"erase_095","95","write","2","1","_"});
        try(var out = new PrintWriter(Files.newBufferedWriter(Path.of(args[2])))) {
            out.println("case\tstep\tmicro\tstate\tclean_row\trow\th\tx\tt4\tequal\tclean\tedited\tT3");
            for (String line:Files.readAllLines(Path.of(args[1])).stream().skip(1).toList()) {
                var row = line.split("\t");
                replay(row[0],row[1],a,b,out);
                check(!out.checkError());
            }
        }
    }
}
