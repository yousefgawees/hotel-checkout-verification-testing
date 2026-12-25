"""Compile baseline and each mutant separately. Default: plain Java checks derived
from JUnit test bodies. Optional --junit-jar PATH uses actual JUnit 5 console."""
import argparse, json, pathlib, re, subprocess, tempfile, xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
CORE=(ROOT/'src/BlueScapeCore.java').read_text()
TEST=(ROOT/'test/HotelCheckoutTest.java').read_text()
MUTANTS=[('M1','Arithmetic','total += 4000','total -= 4000'),('M2','Arithmetic','total += f.price','total -= f.price'),('M3','Arithmetic','total += 2200','total *= 2200'),('M4','Constant','total += 2200','total += 2000'),('M5','Constant','total += 1200','total += 1300'),('M6','Logical',"answer == 'y' || answer == 'Y'","answer == 'y' && answer == 'Y'"),('M7','Equivalent operand swap',"answer == 'y' || answer == 'Y'","answer == 'Y' || answer == 'y'"),('M8','Loop boundary','k < food.size()','k <= food.size()'),('M9','Loop boundary','k < food.size()','k < food.size() - 1'),('M10','Off-by-one','MENU[f.itemno - 1]','MENU[f.itemno]'),('M11','Off-by-one','MENU[f.itemno - 1]','MENU[f.itemno - 2]'),('M12','Relational',"answer == 'y' || answer == 'Y'","answer != 'y' || answer == 'Y'")]
METHODS=re.findall(r'void (t\d+)\(',TEST)
assert len(METHODS)==8

def plain_source():
    t=re.sub(r'^import (?:static )?org\.junit\..*;\n','',TEST,flags=re.M)
    t=re.sub(r'^\s*@(?:Test|DisplayName\([^\n]*\))\s*\n','\n',t,flags=re.M)
    t=t.replace('public class HotelCheckoutTest','public class PlainChecks')
    extra='''
    static void assertTrue(boolean x) { if (!x) throw new AssertionError("expected true"); }
    static void assertFalse(boolean x) { if (x) throw new AssertionError("expected false"); }
    static void assertEquals(Object a,Object b) { if (!java.util.Objects.equals(a,b)) throw new AssertionError("expected " + a + " but was " + b); }
    static void assertEquals(double a,double b,double d) { if (Double.isNaN(b) || Math.abs(a-b)>d) throw new AssertionError("expected " + a + " but was " + b); }
    static <T extends Throwable> T assertThrows(Class<T> type,Runnable action) {
        try { action.run(); } catch(Throwable e) { if(type.isInstance(e)) return type.cast(e); throw new AssertionError("wrong exception: " + e); }
        throw new AssertionError("missing exception " + type.getSimpleName());
    }
    static void run(String id,Runnable action) { try { action.run(); System.out.println(id+" PASS"); } catch(Throwable e) { System.out.println(id+" FAIL "+e); } }
    public static void main(String[] args) { PlainChecks p = new PlainChecks();
'''
    extra+='\n'.join(f'        run("{m.upper()}",p::{m});' for m in METHODS)+'\n    }\n'
    return t.rstrip()[:-1]+extra+'}\n'

def run(src,jar):
    with tempfile.TemporaryDirectory() as td:
        p=pathlib.Path(td); (p/'BlueScapeCore.java').write_text(src)
        name='HotelCheckoutTest' if jar else 'PlainChecks'
        (p/(name+'.java')).write_text(TEST if jar else plain_source())
        cmd=['javac','--release','17','-d',td]
        if jar: cmd+=['-cp',str(jar)]
        subprocess.run(cmd+[str(p/'BlueScapeCore.java'),str(p/(name+'.java'))],check=True,capture_output=True,text=True)
        if jar:
            proc=subprocess.run(['java','-jar',str(jar),'execute','--class-path',td,'--select-class',name,'--reports-dir',str(p/'reports'),'--disable-ansi-colors'],capture_output=True,text=True)
            xml=p/'reports/TEST-junit-jupiter.xml'
            if not xml.exists(): raise RuntimeError(proc.stdout+proc.stderr)
            cases={}
            for tc in ET.parse(xml).iter('testcase'):
                mid=tc.attrib['name'].split('(')[0].upper()
                if mid.lower() not in METHODS: raise RuntimeError('Unrecognized test '+mid)
                fail=tc.find('failure'); err=tc.find('error'); issue=fail if fail is not None else err
                if tc.find('skipped') is not None: raise RuntimeError('Skipped test')
                cases[mid]='PASS' if issue is None else 'FAIL '+issue.attrib.get('message','failure')
        else:
            proc=subprocess.run(['java','-cp',td,name],check=True,capture_output=True,text=True)
            cases=dict(line.split(' ',1) for line in proc.stdout.splitlines() if re.match(r'^T\d+ (PASS|FAIL)',line))
        if len(cases)!=len(METHODS): raise RuntimeError('Incomplete test run: '+str(cases))
        return cases

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--junit-jar',type=pathlib.Path);args=ap.parse_args();jar=args.junit_jar.resolve() if args.junit_jar else None
    mode='JUnit Platform console' if jar else 'Independent plain Java checks (not JUnit)'
    base=run(CORE,jar); assert all(v=='PASS' for v in base.values()),base
    rows=[]; print(mode); print('Baseline:',base,flush=True)
    for mid,cat,old,new in MUTANTS:
        assert CORE.count(old)==1,(mid,old)
        cases=run(CORE.replace(old,new,1),jar); killed=[i for i,v in cases.items() if v.startswith('FAIL')]
        row=dict(id=mid,category=cat,original=old,mutant=new,killed_by=killed,failures={i:cases[i] for i in killed},status='Killed' if killed else 'Equivalent' if mid=='M7' else 'Survived')
        rows.append(row);print(mid,row['status'],', '.join(killed) or '-',flush=True)
    count=sum(r['status']=='Killed' for r in rows); eq=sum(r['status']=='Equivalent' for r in rows)
    data=dict(mode=mode,java_version=subprocess.run(['java','-version'],capture_output=True,text=True).stderr.strip(),baseline=base,mutants=rows,killed=count,equivalent=eq,raw_rate=100*count/len(rows),adjusted_score=100*count/(len(rows)-eq))
    path=ROOT/'evidence'/('mutation_results_junit.json' if jar else 'mutation_results_plain.json');path.write_text(json.dumps(data,indent=2));print(f'Killed {count}/{len(rows)}; adjusted score {data["adjusted_score"]:.1f}%');print('Saved',path.name)
if __name__=='__main__': main()
