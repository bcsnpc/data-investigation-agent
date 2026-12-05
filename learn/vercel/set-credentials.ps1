$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$link=Get-Content .vercel/project.json -Raw | ConvertFrom-Json
if($link.projectId -ne 'prj_rXeerQne49FKDOL7jFLhQRBYGWgS'){throw 'Wrong project'}
$username=Read-Host 'Username'
$first=Read-Host 'Password (at least 12 characters)' -AsSecureString
$second=Read-Host 'Repeat password' -AsSecureString
$a=[IntPtr]::Zero;$b=[IntPtr]::Zero
try {
$a=[Runtime.InteropServices.Marshal]::SecureStringToBSTR($first)
$b=[Runtime.InteropServices.Marshal]::SecureStringToBSTR($second)
$plain=[Runtime.InteropServices.Marshal]::PtrToStringBSTR($a)
$again=[Runtime.InteropServices.Marshal]::PtrToStringBSTR($b)
if($plain.Length -lt 12 -or $plain -cne $again -or [string]::IsNullOrWhiteSpace($username)){throw 'Check username and matching passwords of at least 12 characters'}
$rng=[Security.Cryptography.RandomNumberGenerator]::Create()
$salt=New-Object byte[] 32;$secret=New-Object byte[] 32
$rng.GetBytes($salt);$rng.GetBytes($secret)
$derive=[Security.Cryptography.Rfc2898DeriveBytes]::new($plain,$salt,600000,[Security.Cryptography.HashAlgorithmName]::SHA256)
$hash='pbkdf2$600000$'+[Convert]::ToBase64String($salt)+'$'+[Convert]::ToBase64String($derive.GetBytes(32))
$values=@{DIA_LEARN_USERNAME=$username;DIA_LEARN_PASSWORD_HASH=$hash;DIA_LEARN_SESSION_SECRET=[Convert]::ToBase64String($secret)}
function Invoke-PrivateCli([string]$arguments,[string]$inputValue) {
$start=New-Object System.Diagnostics.ProcessStartInfo
$start.FileName=$env:ComSpec
$start.Arguments="/d /c npx.cmd vercel $arguments --scope cbusa2025-5184s-projects"
$start.WorkingDirectory=$PSScriptRoot
$start.UseShellExecute=$false;$start.CreateNoWindow=$true
$start.RedirectStandardInput=$true;$start.RedirectStandardOutput=$true;$start.RedirectStandardError=$true
$process=[Diagnostics.Process]::Start($start)
$outputTask=$process.StandardOutput.ReadToEndAsync();$errorTask=$process.StandardError.ReadToEndAsync()
$process.StandardInput.WriteLine($inputValue);$process.StandardInput.Close();$process.WaitForExit()
$exitCode=$process.ExitCode;$output=$outputTask.GetAwaiter().GetResult();$null=$errorTask.GetAwaiter().GetResult();$process.Dispose()
if($exitCode -ne 0){throw "Credential CLI failed (exit $exitCode)"}
return $output
}
foreach($name in $values.Keys){$null=Invoke-PrivateCli "env add $name production --sensitive --force --yes" $values[$name]}
# Set both targets on the existing sensitive entries without retrieving values.
$metadata=Invoke-PrivateCli 'api /v9/projects/dia-learn/env' '' | ConvertFrom-Json
foreach($entry in $metadata.envs){if($values.ContainsKey($entry.key)){
$null=Invoke-PrivateCli "api /v9/projects/dia-learn/env/$($entry.id) --method PATCH --input - --silent" '{"target":["production","preview"]}'
}}
$metadata=$null
Write-Host 'Credentials set'
}finally{
if($a -ne [IntPtr]::Zero){[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($a)}
if($b -ne [IntPtr]::Zero){[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b)}
if($derive){$derive.Dispose()};if($rng){$rng.Dispose()}
if($secret){[Array]::Clear($secret,0,$secret.Length)}
$plain=$again=$hash=$values=$username=$null
$first.Dispose();$second.Dispose()
}
