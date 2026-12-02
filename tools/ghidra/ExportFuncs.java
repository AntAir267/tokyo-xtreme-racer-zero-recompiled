// Writes every function Ghidra found as "address size name" to the file given as the script argument.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import java.io.PrintWriter;

public class ExportFuncs extends GhidraScript {
    @Override
    public void run() throws Exception {
        String out = getScriptArgs()[0];
        try (PrintWriter w = new PrintWriter(out)) {
            w.println("# " + currentProgram.getLanguageID() + " " + currentProgram.getCompilerSpec().getCompilerSpecID());
            for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
                w.printf("%08x %d %s%n", f.getEntryPoint().getOffset(), f.getBody().getNumAddresses(), f.getName());
            }
        }
    }
}
