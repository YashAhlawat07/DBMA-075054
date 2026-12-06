# run_all.ps1 -- reproduce Assignment 1 end to end (PowerShell). Run from the repository root.
# Requires: Python 3.12+, a running mongod on 127.0.0.1:27017, mongosh on PATH or in tools\mongosh\...
param([string]$Mongosh = "")
$ErrorActionPreference = "Stop"
if (-not $Mongosh) {
  $cmd = Get-Command mongosh -ErrorAction SilentlyContinue
  if ($cmd) { $Mongosh = $cmd.Source } else { $Mongosh = (Get-ChildItem tools -Recurse -Filter mongosh.exe | Select-Object -First 1).FullName }
}
function Run-Mongo($file, $out) {
  & $Mongosh --quiet --file $file 2>&1 | Out-File -Encoding utf8 $out
  if ($LASTEXITCODE -ne 0) { throw "mongosh failed: $file" }
}
python assignment1/scripts/01_generate_raw_data.py
python assignment1/scripts/02_clean_validate.py
python assignment1/scripts/03_test_validators.py | Out-File -Encoding utf8 assignment1/outputs/validator_selftest.txt
Run-Mongo assignment1/mongodb/01_setup_and_load.js assignment1/outputs/01_setup_and_load.txt
Run-Mongo assignment1/queries/02_crud_demo.js assignment1/outputs/02_crud_demo.txt
Run-Mongo assignment1/queries/03_find_queries.js assignment1/outputs/03_find_queries.txt
Run-Mongo assignment1/queries/04_relationship_queries.js assignment1/outputs/04_relationship_queries.txt
Run-Mongo assignment1/queries/05_export_results.js assignment1/outputs/05_export_results.txt
python assignment1/scripts/04_verify_outputs.py
