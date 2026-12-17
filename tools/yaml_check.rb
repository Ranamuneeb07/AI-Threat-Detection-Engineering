# Independent general-purpose YAML parser on the hosted runner.
require "yaml"

files = Dir["detections/*/rule.yaml"]
raise "Unexpected rule count" unless files.size == 5
files.each do |file|
  rule = YAML.safe_load(File.read(file), aliases: false)
  query = File.read(File.join(File.dirname(file), "query.kql")).strip
  raise file unless rule.fetch("query").start_with?(query)
  raise file unless rule.fetch("triggerThreshold") == 0
  raise file unless rule.fetch("kind") == "Scheduled" && rule.fetch("status") == "InPreview"
end
workflow = YAML.safe_load(File.read(".github/workflows/checks.yml"), aliases: false)
raise "Missing CI job" unless workflow.fetch("jobs").key?("verify")
puts "Parsed five rules and the workflow."
