import automata.turing.*;
import javax.xml.parsers.DocumentBuilderFactory;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.regex.Pattern;

/** Probe the four blank-to-terminator writes in the pinned three-tape model. */
public class Probe {
    static final int[] ROWS={17,23,29,44}, FROM={30,14,17,19};
    static final Pattern GRAMMAR=Pattern.compile("_*(?:1{1,4}0)+_*");
    static final PrintStream log = System.out;
    static final int ACTIONS=64, MICRO=100000;
    record End(int state,String outcome,int steps,int micro,List<String> cells,List<Integer> heads) {}
    static String tape(Tape t){return t.getContents().replace(Tape.BLANK,'_');}
    static String diff(End a,End b) {
        if(a==null || !List.of("A","R").contains(a.outcome) || !List.of("A","R").contains(b.outcome))return "NA";
        StringJoiner r=new StringJoiner(",");
        if(a.state!=b.state || !a.outcome.equals(b.outcome))r.add("control");
        if(a.steps!=b.steps)r.add("steps");
        if(a.micro!=b.micro)r.add("micro");
        for(int i=0;i<3;i++) {
            if(!a.cells.get(i).equals(b.cells.get(i)))r.add("T"+(i+1));
            if(!a.heads.get(i).equals(b.heads.get(i)))r.add("h"+(i+1));
        }
        return r.length()==0?"same":r.toString();
    }

    static End run(TuringMachine m, String[] line,int edit,End base,PrintStream traces) {
        var sim = new TMSimulator(m);
        var initial=sim.getInitialConfigurations(Arrays.copyOfRange(line,1,4));
        CompareJflap.require(initial.length==1,"Initial configurations");
        TMConfiguration c=(TMConfiguration)initial[0];
        int steps=-1,left=0,right=0,bad=-1,nBad=0,last=-1;
        int[] hits=new int[ROWS.length];
        int[] first=new int[ROWS.length];
        for(int micro=0; ; micro++) {
            var t=c.getTapes();
            int s=c.getCurrentState().getID();
            if(s==22)left++;
            if(s==30)right++;
            boolean start=s==0 && t[0].getTapeHead()==tape(t[0]).indexOf('1');
            boolean accept=c.isAccept();
            CompareJflap.require(accept==(s==33),"Acceptance mismatch");
            if(start||accept)steps++;
            String outcome=accept?"A":start&&steps==ACTIONS?"LIMIT":micro==MICRO?"MICRO_LIMIT":"V";
            String t2=tape(t[1]);
            int h2=t[1].getTapeHead();
            String t3=start||accept?tape(t[2]):"";
            int h3=t[2].getTapeHead();
            int site=-1;
            if(t[1].readChar()==Tape.BLANK && t[2].readChar()=='1') {
                for(int i=0;i<4;i++)if(s==FROM[i] && t[0].readChar()==(i==3?'0':'1')) site=i;
            }
            TMConfiguration next=null;
            if(outcome.equals("V")){
                next=CompareJflap.next(sim,c);
                if(next==null){
                    boolean end=s==11 && t[0].getTapeHead()>tape(t[0]).lastIndexOf('0');
                    outcome=end?"R":"STUCK";
                    if(end)t3=tape(t[2]);
                } else if(site!=-1) {
                    CompareJflap.require(next.getCurrentState().getID()==new int[]{25,16,22,13}[site],"Wrong target");
                    if(hits[site]++==0) first[site]=micro+1;
                }
            }
            if(start||accept||outcome.equals("R")){
                if(!GRAMMAR.matcher(t2).matches()){
                    if(bad<0)bad=steps;
                    nBad++;last=steps;
                }
                if(edit<0 || nBad>0 || !outcome.equals("V"))
                    traces.println(String.join("\t",line[0],""+edit,outcome,""+steps,""+micro,""+left,""+right,
                               ""+h2,t2,""+h3,t3));
            }
            if(!outcome.equals("V")){
                var stop=new End(s,outcome,steps,micro,Arrays.stream(t).map(Probe::tape).toList(),
                                            Arrays.stream(t).map(Tape::getTapeHead).toList());
                log.println(String.join("\t",line[0],""+edit,outcome,""+steps,""+micro,""+s,""+bad,""+last,""+nBad,
                            diff(base,stop),""+hits[0],""+hits[1],""+hits[2],""+hits[3],
                            ""+first[0],""+first[1],""+first[2],""+first[3],
                            t[1].readChar()==Tape.BLANK?"_":""+t[1].readChar()));
                return stop;
            }
            c=next;
        }
    }

    public static void main(String[] args)throws Exception{
        System.setOut(new PrintStream(OutputStream.nullOutputStream()));
        var doc=DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(Path.of(args[0]).toFile());
        List<TuringMachine> ms=new ArrayList<>();
        ms.add(Run.load(doc,null));
        for(int r:ROWS)ms.add(Run.load(doc,new String[]{"erase",""+r,"write","2","0","_"}));
        log.println("case\tedit\toutcome\tstep\tmicro\tcontrol\tbad\tlast\tnbad\tdiff\th17\th23\th29\th44\tfirst17\tfirst23\tfirst29\tfirst44\tread2");
        try(var traces=new PrintStream(Files.newOutputStream(Path.of(args[2])))){
            traces.println("case\tedit\tevent\tstep\tmicro\tleft\tright\th2\tt2\th3\tt3");
            for(String row: Files.readAllLines(Path.of(args[1]))){
                var fields=row.split("\t",-1);
                var base=run(ms.get(0),fields,-1,null,traces);
                for(int i=0;i<4;i++)run(ms.get(i+1),fields,ROWS[i],base,traces);
            }
            CompareJflap.require(!traces.checkError()&&!log.checkError(),"Output failure");
        }
    }
}
