"""Title cards before the stages: PARALLEL/STGT.BIN pictures 1-98 (1-30 also in SUBTIT.BIN)."""
from names import STAGES
CARDS = STAGES[:30] + """Surrounded|Break the Defense Line|Beyond the Canyon|The Waiting Enemy|Meet the Supply Unit|The Chase Begins|To the Sea|The Last Ground Battle
Enemy Target: Jaburo|Mountain Supply Line|Hunting the Remnants|Mountain Base|Hit the Main Fortress|Enemy Shore Landing|Desert of Death|Burning Sands
Island Battlefield|Jungle Nightmare|Enemy in the Jungle|Enemy Mine Found|Rich Ore Deposits|Desert Struggle|Scorching Battle|Through the Highlands
Racing Wind|Enemy Mining Zone|Protect the Medeas|Calm Before the Battle|Prelude to Odessa|Terror... Again|Jungle Fortress|Highland Test Site
The Far Horizon|Beyond the Mirage|Port Town at War|Desert Base Battle|Battle in the Ruins|Battle in Paradise|Peace on the Open Sea|Battle in the Sky
Across the Sea|To the Horizon|Strait of Intrigue|The Strait's Exit|Cut the Supply Route|Into Space|Sea of Stars|Destroy the Patrol
Enemy in the Ruins|Battle at a Neutral Side|Ruined Training Ground|Diversion|All-Out War|Battlefield in the Void|Battle in Space|The Course of Battle
Break the Patrol Line|Fleet Showdown|Granada's Reinforcements|Zeon's Strongest Unit|Chase the Fleeing Ships|Moon Landing Operation|Showdown at Granada|The Last Battle
Zeon's New Weapon|Zeon's Defense Net|Defeat the Enemy|Operation Recapture""".replace('\n', '|').split('|')
assert len(CARDS) == 98, len(CARDS)
