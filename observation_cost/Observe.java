import automata.turing.*;
import file.XMLCodec;
import java.nio.file.*;
import java.util.*;
import java.lang.management.ManagementFactory;

/** Paired evaluation of selected checks on clean, identical executions.
 * Run from the project root. The simulated transition sequence never changes. */
public class Observe {
    static final String[] MODES = {"last","ends","even","all"};
    static final int[][] ORDER = {{0,1,3,2},{1,2,0,3},{2,3,1,0},{3,0,2,1}};
    static final Map<String,List<String[]>> refs = new LinkedHashMap<>();
    static final List<String[]> inputs = new ArrayList<>();
    static TuringMachine model;
    static int samples;
    static void require(boolean b){if(!b) throw new IllegalStateException("Replay mismatch");}
    static int one(String[] test, int mode) {
        var expected = refs.get(test[0]);
        var sim = new TMSimulator(model);
        var current = (TMConfiguration)sim.getInitialConfigurations(new String[]{test[1],"","",""})[0];
        int origin = 0, n = 0;
        for(int micro=0; micro<=100000; micro++){
            var tapes = current.getTapes();
            int cursor = tapes[1].getTapeHead();
            int size = tapes[1].getContents().length();
            String phase = current.getCurrentState().getName();
            if(phase.equals("READY") || phase.equals("ACCEPT") || phase.equals("REJECT")){
                if(n==0)origin=cursor;
                boolean end=!phase.equals("READY") || n==20;
                if(end || (mode>0 && n==0) || (mode==2 && n%2==0) || mode==3){
                    String[] row=expected.get(n);
                    String log=TraceJflap.moves(tapes[3]);
                    int h=log.chars().map(c -> c=='L' ? -1 : c=='R' ? 1 : 0).sum();
                    require(phase.equals(row[2]) && TraceJflap.bits(tapes[2]).equals(row[3]) &&
                            cursor-origin==h && h==Integer.parseInt(row[4]) &&
                            TraceJflap.data(tapes[1].getContents(),origin).equals(row[5]) &&
                            log.equals(row[6]) && log.length()==Integer.parseInt(row[1]));
                    samples++;
                }
                n++;
                if(end){
                    require(n==expected.size() && micro==Integer.parseInt(expected.get(n-1)[7]));
                    return micro;
                }
            }
            current=TraceJflap.advance(sim,current);
            var next=current.getTapes()[1];
            if(cursor==0 && next.getTapeHead()==0 && next.getContents().length()>size) origin++;
        }
        throw new IllegalStateException("Microstep cap");
    }
    public static void main(String[] args)throws Exception{
        System.setProperty("java.awt.headless","true");
        model=(TuringMachine)new XMLCodec().decode(Path.of("model/mtu.jff").toFile(),new HashMap<>());
        Files.lines(Path.of("results/inputs.tsv")).skip(1).forEach(s->inputs.add(s.split("\t",-1)));
        Files.lines(Path.of("results/baseline.tsv")).skip(1).map(s->s.split("\t",-1))
            .forEach(v->refs.computeIfAbsent(v[0],k->new ArrayList<>()).add(v));
        require(inputs.size()==759 && refs.size()==759);
        var bean=(com.sun.management.ThreadMXBean)ManagementFactory.getThreadMXBean();
        require(bean.isThreadAllocatedMemorySupported() && bean.isCurrentThreadCpuTimeSupported());
        bean.setThreadAllocatedMemoryEnabled(true);bean.setThreadCpuTimeEnabled(true);
        System.out.println("block\tposition\tmode\tcases\tviews\tmicro\twall_ns\tcpu_ns\tallocated_bytes");
        for(int b=-4;b<12;b++){
            int position=0;
            for(int mode:ORDER[Math.floorMod(b,4)]){
                int micro=0; samples=0;
                long alloc=bean.getCurrentThreadAllocatedBytes(), cpu=bean.getCurrentThreadCpuTime();
                long start=System.nanoTime();
                for(var r:inputs)micro+=one(r,mode);
                long elapsed=System.nanoTime()-start;
                cpu=bean.getCurrentThreadCpuTime()-cpu; alloc=bean.getCurrentThreadAllocatedBytes()-alloc;
                if(b>=0)System.out.printf("%d\t%d\t%s\t%d\t%d\t%d\t%d\t%d\t%d%n",
                    b,position,MODES[mode],inputs.size(),samples,micro,elapsed,cpu,alloc);
                position++;
            }
        }
    }
}
