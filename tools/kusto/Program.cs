// Static analysis only. No cluster connection or query submission.
using System.Text.Json;
using Kusto.Language;
using Kusto.Language.Symbols;

var schema = JsonDocument.Parse(File.ReadAllText("docs/schema.json")).RootElement;
var tables = schema.EnumerateObject().Select(table => {
    var columns = table.Value.GetProperty("fields").EnumerateObject()
        .Select(col => $"{col.Name}:{col.Value.GetString()}");
    return new TableSymbol(table.Name, $"({string.Join(", ", columns)})");
}).ToArray();
var globals = GlobalState.Default.WithDatabase(new DatabaseSymbol("lab", tables));
int errors = 0, total = 0;
void Analyze(string name, string query, bool synthetic) {
    var result = KustoCode.ParseAndAnalyze(query, synthetic ? GlobalState.Default : globals);
    foreach (var d in result.GetDiagnostics()) {
        Console.WriteLine($"{name}@{d.Start} {d.Severity} {d.Code} {d.Message}");
        if (d.Severity == "Error") errors++;
    }
    total++;
}
foreach (var path in Directory.EnumerateFiles("detections", "*.kql", SearchOption.AllDirectories))
    Analyze(path, File.ReadAllText(path), path.EndsWith("replay.kql"));
foreach (var path in Directory.EnumerateFiles("detections", "rule.yaml", SearchOption.AllDirectories)) {
    // check.py enforces a final literal query block with exactly two spaces.
    var body = File.ReadAllLines(path).SkipWhile(x => x != "query: |").Skip(1);
    Analyze(path, string.Join("\n", body.Select(l => l[2..])), false);
}
foreach (var file in Directory.EnumerateFiles("local/variants", "D??-replay.kql"))
    Analyze(file, File.ReadAllText(file), true);
// Check the exact substitution described in the D02 investigation.
var replay = File.ReadAllText("detections/D02/replay.kql").Split("// SCORING BLOCK");
var example = File.ReadAllText("docs/investigation.md").ReplaceLineEndings("\n").Split("```kusto\n");
if (replay.Length != 2 || example.Length != 2 || !example[1].Contains("\n```"))
    throw new InvalidDataException("Missing D02 walkthrough boundary");
Analyze("D02 walkthrough", replay[0] + example[1].Split("\n```")[0], true);
Console.WriteLine($"{total} queries analyzed including the D02 walkthrough. {errors} errors. No queries executed.");
return errors == 0 && total == 54 ? 0 : 1;
