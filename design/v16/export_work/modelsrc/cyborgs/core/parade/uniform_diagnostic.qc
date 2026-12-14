// V15 diagnostic manual compilation candidate. Read SOURCE_STATUS.md before compiling.
$modelname "groennerland/cyborgs/core/parade.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials "models/groennerland/cyborgs/core/parade/"
$body "uniform" "mesh/body.smd"
$bodygroup "sensors"
{
    studio "mesh/part_sensors.smd"
    blank
}
$bodygroup "service"
{
    studio "mesh/part_service.smd"
    blank
}
$bodygroup "terminal"
{
    studio "mesh/part_terminal.smd"
    blank
}
$sequence "reference" "anim/idle.smd" fps 1
$illumposition 0 0 38
