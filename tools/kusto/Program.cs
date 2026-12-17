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
Console.WriteLine($"{total} queries analyzed. {errors} errors. No queries executed.");
return errors == 0 && total == 53 ? 0 : 1;
