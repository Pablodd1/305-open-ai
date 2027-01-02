<#
.SYNOPSIS
    Mirrors the Jas305 AI Culture MIT repository cleanly across GitHub, Codeberg, SourceForge, and self-hosted Gitea.

.DESCRIPTION
    Configures and pushes the current branch and tags to all configured open-source Git hubs.
    Never hardcodes credentials or tokens; relies on local git credential manager / SSH keys or
    remote URLs supplied via parameters or environment variables:
      - MIRROR_GITHUB_URL      (defaults to existing 'origin' remote)
      - MIRROR_CODEBERG_URL    (e.g., https://codeberg.org/<user>/305-open-ai.git)
      - MIRROR_SOURCEFORGE_URL (e.g., ssh://<user>@git.code.sf.net/p/305-open-ai/code)
      - MIRROR_GITEA_URL       (e.g., https://git.yourdomain.com/<user>/305-open-ai.git)

.EXAMPLE
    .\scripts\mirror_sync.ps1 -DryRun

.EXAMPLE
    .\scripts\mirror_sync.ps1 -CodebergUrl "https://codeberg.org/Pablodd1/305-open-ai.git" -SourceForgeUrl "ssh://pablodd1@git.code.sf.net/p/305-open-ai/code"
#>

[CmdletBinding()]
param(
    [string]$Branch = "main",
    [string]$GitHubUrl = $env:MIRROR_GITHUB_URL,
    [string]$CodebergUrl = $env:MIRROR_CODEBERG_URL,
    [string]$SourceForgeUrl = $env:MIRROR_SOURCEFORGE_URL,
    [string]$GiteaUrl = $env:MIRROR_GITEA_URL,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

function Ensure-GitRemote {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$Url
    )

    $existing = git remote
    if ($existing -contains $Name) {
        $currentUrl = (git remote get-url $Name).Trim()
        if ($currentUrl -ne $Url) {
            if ($DryRun) {
                Write-Host "[DRY-RUN] Would update remote '$Name' -> $Url" -ForegroundColor Yellow
            } else {
                git remote set-url $Name $Url
                if ($LASTEXITCODE -ne 0) { throw "Failed to update remote '$Name'." }
                Write-Host "[OK] Updated remote '$Name' -> $Url" -ForegroundColor Green
            }
        }
    } else {
        if ($DryRun) {
            Write-Host "[DRY-RUN] Would add remote '$Name' -> $Url" -ForegroundColor Yellow
        } else {
            git remote add $Name $Url
            if ($LASTEXITCODE -ne 0) { throw "Failed to add remote '$Name'." }
            Write-Host "[OK] Added remote '$Name' -> $Url" -ForegroundColor Green
        }
    }
}

function Push-ToRemote {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$BranchName
    )

    if ($DryRun) {
        Write-Host "[DRY-RUN] git push $Name $BranchName --tags" -ForegroundColor Cyan
        return
    }

    Write-Host "[SYNC] Pushing '$BranchName' + tags to '$Name'..." -ForegroundColor Cyan
    git push $Name $BranchName
    if ($LASTEXITCODE -ne 0) { throw "Failed pushing branch '$BranchName' to '$Name'." }

    git push $Name --tags
    if ($LASTEXITCODE -ne 0) { throw "Failed pushing tags to '$Name'." }

    Write-Host "[DONE] Synced '$Name' successfully." -ForegroundColor Green
}

# Verify we are inside a git repository
$prevPref = $ErrorActionPreference
$ErrorActionPreference = "Continue"
$inRepo = git rev-parse --is-inside-work-tree 2>&1
$revParseCode = $LASTEXITCODE
$ErrorActionPreference = $prevPref
if ($revParseCode -ne 0 -or ($inRepo | Out-String).Trim() -ne "true") {
    throw "Current directory is not a Git repository."
}

$targets = [ordered]@{}

if ([string]::IsNullOrWhiteSpace($GitHubUrl)) {
    $existingRemotes = @(git remote)
    if ($existingRemotes -contains "origin") {
        $originUrl = (git remote get-url origin)
        if ($LASTEXITCODE -eq 0 -and -not [string]::IsNullOrWhiteSpace($originUrl)) {
            $targets["origin"] = $originUrl.Trim()
        }
    }
} else {
    $targets["origin"] = $GitHubUrl.Trim()
}

if (-not [string]::IsNullOrWhiteSpace($CodebergUrl)) {
    $targets["codeberg"] = $CodebergUrl.Trim()
}
if (-not [string]::IsNullOrWhiteSpace($SourceForgeUrl)) {
    $targets["sourceforge"] = $SourceForgeUrl.Trim()
}
if (-not [string]::IsNullOrWhiteSpace($GiteaUrl)) {
    $targets["gitea"] = $GiteaUrl.Trim()
}

if ($targets.Count -eq 0) {
    throw "No target remotes configured. Set -CodebergUrl / -SourceForgeUrl / -GiteaUrl or configure 'origin'."
}

Write-Host "=== Jas305 AI Culture Multi-Hub Mirror Sync (Branch: $Branch) ===" -ForegroundColor Magenta
foreach ($entry in $targets.GetEnumerator()) {
    Ensure-GitRemote -Name $entry.Key -Url $entry.Value
    Push-ToRemote -Name $entry.Key -BranchName $Branch
}

Write-Host "=== Mirror Sync Complete ($($targets.Count) hub(s)) ===" -ForegroundColor Green
