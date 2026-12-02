// Decompiles the functions at the given addresses (script args: OUTDIR addr addr ...) into
// OUTDIR/<addr>.c, skipping ones already there.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import java.io.*;

public class Decompile extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] a = getScriptArgs();
        File dir = new File(a[0]);
        DecompInterface d = new DecompInterface();
        d.openProgram(currentProgram);
        for (int i = 1; i < a.length; i++) {
            File out = new File(dir, a[i] + ".c");
            if (out.exists()) continue;
            Address addr = toAddr(Long.parseLong(a[i], 16));
            Function f = getFunctionContaining(addr);
            if (f == null) f = createFunction(addr, null);
            if (f == null) { println("no function at " + a[i]); continue; }
            DecompileResults r = d.decompileFunction(f, 120, monitor);
            try (PrintWriter w = new PrintWriter(out)) {
                w.println("// " + f.getName() + " @ " + f.getEntryPoint() + " size " + f.getBody().getNumAddresses());
                w.println(r.decompileCompleted() ? r.getDecompiledFunction().getC() : "// failed: " + r.getErrorMessage());
            }
        }
    }
}
