import automata.turing.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.xml.parsers.DocumentBuilderFactory;

/** Direct paired observations before F1 marks a delimiter and R4 returns over it. */
class Context extends Contact {
    record Before(int h,int x,int lo,int hi,char read) {}
    static Before before(Track track) {
        var tape = track.c.getTapes()[1];
        int h = tape.getTapeHead();
        var s = tape.getContents();
        int lo=0, hi=s.length()-1;
        while (lo<s.length() && s.charAt(lo)==Tape.BLANK) lo++;
        while (hi>=0 && s.charAt(hi)==Tape.BLANK) hi--;
        check(lo<=hi);
        char read = tape.readChar();
        check(s.charAt(h)==read);
        return new Before(h,h-track.origin,lo,hi,read==Tape.BLANK?'_':read);
    }

    static void inspect(String key,String word,TuringMachine clean,TuringMachine edited,
                        PrintWriter out,PrintWriter returns) {
        Track a=new Track(clean,word), b=new Track(edited,word);
        int step=-1, visits=0;
        for(int micro=1;micro<=100000;micro++) {
            check(a.c.getCurrentState().getID()==b.c.getCurrentState().getID());
            boolean mark=a.c.getCurrentState().getName().equals("F1")
                       && a.c.getTapes()[1].readChar()!='0';
            boolean back=a.c.getCurrentState().getName().equals("R4")
                       && a.c.getTapes()[1].readChar()!='0';
            Before p=(mark||back)?before(a):null, q=(mark||back)?before(b):null;
            int ra=a.step(false), rb=b.step(true);
            check(mark==(ra==45||ra==47) && mark==(rb==45||rb==47));
            check(back==(ra==110||ra==112) && back==(rb==110||rb==112));
            if(mark || back) {
                check(p.h==q.h && p.x==q.x && p.lo==q.lo && p.hi==q.hi);
                var destination=mark?out:returns;
                destination.println(String.join("\t",key,""+step,""+micro,""+p.h,""+p.x,""+p.lo,""+p.hi,
                                        ""+ra,""+p.read,""+rb,""+q.read));
            }
            if(back) {
                check(a.c.getCurrentState().getName().equals("M6"));
                check(b.c.getCurrentState().getName().equals("M6"));
                for(Track track:new Track[]{a,b}) {
                    var t=track.c.getTapes()[1];
                    check(t.getTapeHead()==p.h+1);
                    char expected=track==a?p.read:q.read;
                    check(t.getContents().charAt(p.h)==(expected=='_'?Tape.BLANK:expected));
                }
            }
            if(mark) {
                check(a.c.getCurrentState().getName().equals("F2"));
                check(b.c.getCurrentState().getName().equals("F2"));
                check(a.c.getTapes()[1].getContents().equals(b.c.getTapes()[1].getContents()));
                check(step==visits);
                visits++;
            }
            if(rb==20 || rb==101) {
                step++;
                check(ra==rb && step==visits);
                if(step==64 && !a.c.getTapes()[2].getContents().replace(String.valueOf(Tape.BLANK),"").equals("00")) {
                    check(key.equals("dup_1111"));
                    return;
                }
            }
            if(a.c.isAccept()) {
                check(b.c.isAccept() && step==visits);
                return;
            }
        }
        throw new IllegalStateException("Unexpected limit "+key);
    }

    public static void main(String[] args) throws Exception {
        var xml=DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(Path.of(args[0]).toFile());
        index(xml);
        var clean=Run.load(xml,null);
        var edit=Run.load(xml,new String[]{"erase_095","95","write","2","1","_"});
        try(var out=new PrintWriter(Files.newBufferedWriter(Path.of(args[2])));
            var returns=new PrintWriter(Files.newBufferedWriter(Path.of(args[3])))) {
            for(var stream:new PrintWriter[]{out,returns}) stream.println("case\tstep\tmicro\th\tx\tlo\thi\tclean_row\tclean_read\tedit_row\tedit_read");
            for(String line:Files.readAllLines(Path.of(args[1])).stream().skip(1).toList()) {
                var row=line.split("\t");
                inspect(row[0],row[1],clean,edit,out,returns);
                check(!out.checkError() && !returns.checkError());
            }
        }
    }
}
