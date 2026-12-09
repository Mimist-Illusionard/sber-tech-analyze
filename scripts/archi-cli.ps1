# Independent workspace avoids locks held by the GUI. Model writes still require exclusive editing.
$ErrorActionPreference = 'Stop'
$archiDirectory = if ($env:ARCHI_HOME) { $env:ARCHI_HOME } else { 'D:\Programms\Archi' }
$launcher = Get-ChildItem -LiteralPath (Join-Path $archiDirectory 'plugins') -Filter 'org.eclipse.equinox.launcher_*.jar' | Select-Object -First 1
if (-not $launcher) { throw 'Archi Eclipse launcher not found' }
$archiProfile = Join-Path $env:APPDATA 'Archi'
$runtimeDirectory = Join-Path (Split-Path $PSScriptRoot) '.runtime'
# Use project-owned Eclipse defaults. The sandboxed Windows Documents folder can
# resolve to C:\Documents, which is not the installed user's scripts directory.
$scriptDefaults = Join-Path $runtimeDirectory 'cli-script-defaults.ini'
@(
    ('com.archimatetool.script/scriptsFolder=' + ($PSScriptRoot -replace '\\', '/'))
    'com.archimatetool.script/commonJSEnabled=false'
) | Set-Content -LiteralPath $scriptDefaults -Encoding utf8
$scriptSettings = Join-Path $runtimeDirectory 'cli-workspace\.metadata\.plugins\org.eclipse.core.runtime\.settings'
New-Item -ItemType Directory -Force -Path $scriptSettings | Out-Null
@(
    'eclipse.preferences.version=1'
    ('scriptsFolder=' + ($PSScriptRoot -replace '\\', '/'))
    'commonJSEnabled=false'
) | Set-Content -LiteralPath (Join-Path $scriptSettings 'com.archimatetool.script.prefs') -Encoding utf8
# The GUI can rewrite its linked profile configuration on shutdown and lose CLI
# provider discovery. Resolve existing bundles in a project-owned configuration;
# do not modify the installation or the user's GUI profile.
$cliConfiguration = Join-Path $runtimeDirectory 'cli-configuration'
$simpleDirectory = Join-Path $cliConfiguration 'org.eclipse.equinox.simpleconfigurator'
New-Item -ItemType Directory -Force -Path $simpleDirectory | Out-Null
$bundleLines = Get-Content -LiteralPath (Join-Path $archiDirectory 'configuration\org.eclipse.equinox.simpleconfigurator\bundles.info') | ForEach-Object {
    if ($_ -and -not $_.StartsWith('#')) {
        $parts = $_.Split(',')
        $parts[2] = ([uri](Join-Path $archiDirectory $parts[2])).AbsoluteUri
        $parts -join ','
    } else { $_ }
}
foreach ($bundleName in @('com.archimatetool.script', 'com.archimatetool.script.commandline')) {
    $bundleFile = Get-ChildItem -LiteralPath (Join-Path $archiProfile 'dropins') -Filter ($bundleName + '_*.jar') | Select-Object -First 1
    if (-not $bundleFile) { throw "Installed jArchi bundle missing: $bundleName" }
    $bundleVersion = $bundleFile.BaseName.Substring($bundleName.Length + 1)
    $bundleLines += "$bundleName,$bundleVersion,$(([uri]$bundleFile.FullName).AbsoluteUri),4,false"
}
$bundleInfoPath = Join-Path $simpleDirectory 'bundles.info'
$bundleLines | Set-Content -LiteralPath $bundleInfoPath -Encoding utf8
$simpleJar = Get-ChildItem -LiteralPath (Join-Path $archiDirectory 'plugins') -Filter 'org.eclipse.equinox.simpleconfigurator_*.jar' | Select-Object -First 1
$frameworkJar = Get-ChildItem -LiteralPath (Join-Path $archiDirectory 'plugins') -Filter 'org.eclipse.osgi_*.jar' | Select-Object -First 1
$compatJar = Get-ChildItem -LiteralPath (Join-Path $archiDirectory 'plugins') -Filter 'org.eclipse.osgi.compatibility.state_*.jar' | Select-Object -First 1
@(
    'eclipse.application=com.archimatetool.commandline.app'
    'eclipse.product=com.archimatetool.editor.product'
    'osgi.bundles.defaultStartLevel=4'
    "org.eclipse.equinox.simpleconfigurator.configUrl=$(([uri]$bundleInfoPath).AbsoluteUri)"
    "osgi.bundles=reference:$(([uri]$simpleJar.FullName).AbsoluteUri)@1:start"
    "osgi.framework=$(([uri]$frameworkJar.FullName).AbsoluteUri)"
    "osgi.framework.extensions=reference:$(([uri]$compatJar.FullName).AbsoluteUri)"
) | Set-Content -LiteralPath (Join-Path $cliConfiguration 'config.ini') -Encoding utf8
& (Join-Path $archiDirectory 'jre\bin\java.exe') '-Dfile.encoding=UTF-8' --add-modules=ALL-SYSTEM -jar $launcher.FullName -install $archiDirectory -configuration $cliConfiguration -data (Join-Path $runtimeDirectory 'cli-workspace') -pluginCustomization $scriptDefaults -application com.archimatetool.commandline.app -consoleLog -nosplash @args
exit $LASTEXITCODE
