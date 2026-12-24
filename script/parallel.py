"""Scrolling narrations before the stages (PRG/PARALLEL.BIN, 49 table entries). Same number of lines as the original, so the scroll keeps its time.
No '!' or '%' in the text: the game uses them as control letters. Line: 236 pixels at most. #1's first line was a programmer's slip in the original."""
N = {
0: """Huge space colonies
float around the Earth,
and half of mankind lives in space.
Universal Century 0079...


Side 3 calls itself the Principality of Zeon
and starts a war of independence
against the Earth Federation.

In little more than the first month,
half of the whole population is dead.
Mankind is terrified by its own deeds...


In the Battle of Loum, early in the war,
the Earth Federation Forces
send three times the strength of Zeon
into a decisive battle.

But it ends in a crushing defeat.
What sinks the Federation's ships
is a mobile suit: the Zaku.

Minovsky particles make radar
and other radio-guided weapons useless.
With them in practical use, Zeon has built
a weapon in human form,
made for close combat in space.

The Earth Federation, far behind,
at last develops
a mobile suit of its own
to stand against Zeon's Zaku.""",
1: """
To take delivery
of the Federation's new mobile suits,
the first of the new Pegasus-class
assault carriers, White Base,
arrives at Side 7...

And so begins the story
that will bring the war to its end...""",
2: """The fighting inside Side 7 is over.
With the mobile suits on board,
White Base leaves port...

But ahead of it
the Zeon light cruiser Musai
lies in wait.""",
3: """White Base has beaten back
the Zeon attack
and escaped from Side 7.

It heads for Luna II,
the Federation's only
stronghold in space.

And near Luna II
it finds a new enemy ship.""",
4: """White Base
reaches Luna II safely.

But the ship is ordered
to go straight on
to Jaburo,
and leaves Luna II behind...

And the Zeon forces
are still in pursuit...""",
5: """Because of the Zeon attack
during atmospheric entry,
White Base strays off course
and is forced down in North America,
deep in Zeon territory.

And the Zeon ground forces
have already closed the ring.""",
6: """White Base heads west
across North America,
hoping to escape to the Pacific.

The Zeon forces bar the way...

The two clash for the second time...""",
7: """White Base heads for the point
where a Medea transport unit
is to hand over
its supplies...

But near that point,
Zeon forces are deployed.""",
8: """White Base has come
within reach of the Pacific.

But first it must break through
Zeon's last line of defense,
in the ruined city
that lies ahead.""",
9: """Having escaped from North America,
the crew of White Base
takes a short rest
on an island in the Pacific.

But a new enemy
will not let them rest.""",
10: """White Base has crossed the Pacific
and reached
the continent of Asia...

It is ordered to take part
in Operation Odessa.
It will cross Eurasia

and make its way
to Europe.""",
11: """White Base, having broken through
the enemy in the desert,
finds a hidden enemy mining base.""",
12: """The base is destroyed,
and White Base
continues west.

But the attacks of the Zeon forces
do not stop.""",
13: """White Base
is about to cross the highlands.

Beyond them,
the Caspian Sea is close at hand.

There is no way
around this place.""",
14: """Past the highlands,
in the desert, a new
enemy mining base is found.

The Odessa region
is now very near.""",
15: """Operation Odessa
is about to begin.

White Base turns northwest
to take on supplies
before the operation.

But the Zeon forces
have learned of the supply run
and are following the Medeas.""",
16: """With its supplies on board,
White Base advances on Odessa.

Ahead of it, Zeon's
European forces, afraid
of an attack from behind,
have drawn up
a line of defense.

Beyond this line lies Odessa.""",
17: """White Base has decided to attack
Zeon's Far East forces.

It sets course for Southeast Asia,
to destroy first
the units that occupy
the islands there.""",
18: """White Base
crosses the South China Sea
and lands in Indochina.

There, jungle units
of Zeon's Far East forces
are deployed and waiting.""",
19: """White Base is to make its way
to Europe
along the Indian Ocean.

In the jungle it finds
a secret enemy base,
takes it for a research station
and begins its attack.""",
20: """Inside the secret base they learn
that a new mobile suit
is being tested on the Deccan Plateau.

White Base
sets out to destroy
the unit there.""",
21: """White Base receives word
that enemy reinforcements are on
their way to the African front.

To keep the Federation units
in Africa out of danger,
it sets out to destroy
this enemy force.""",
22: """To take on supplies again,
White Base heads for the desert
of the Arabian Peninsula.

But there it runs into the rear guard
of the enemy reinforcements.""",
23: """Ahead of the Federation landing,
White Base launches
a surprise attack on an enemy base.

It is the prelude to Operation Odessa.""",
24: "",
30: """Operation Odessa has begun at last.

This battle will decide
the course of the war,
and both sides throw in
every last unit they have.""",
31: """To repair the damage
from Operation Odessa,
White Base enters port
at Belfast in Northern Ireland.

But behind it creeps the shadow
of a Zeon submarine fleet...""",
32: """White Base
leaves Northern Ireland behind

and heads for Jaburo,
its original destination.

But on the way...""",
33: """The Zeon forces try to make up
for their defeat at Odessa.

Their target:
Jaburo, the Federation's headquarters...""",
34: """White Base leaves Mother Earth
and returns to space.

It is the beginning of a new fight
against Zeon's space forces.""",
35: """The next enemy
is Zeon's Earth orbit fleet.

It must not stand in the way
of the Federation fleet
that follows behind.""",
36: """White Base takes a false course
to mislead the enemy.

Its destination is neutral Side 6.
While White Base is in port,
the enemy gathers its forces

and waits for it to leave,
just outside neutral space.""",
38: """The Federation's attack
on Solomon has begun.

White Base,
as the spearhead of the main fleet,
opens the attack
on Solomon
ahead of all the others.""",
39: """The Federation forces
have broken into Solomon,
but many of the enemy
are still left.

The battle of Solomon
is not over yet...""",
40: """White Base joins the hunt
for the enemies
who fled from Solomon.

It searches
all of Side 5,
a shoal zone full of wrecks.""",
41: """White Base
sets course from Texas
for Side 3, the Principality of Zeon.

On the way
it meets an enemy fleet
sent to retake Solomon.""",
42: """The fleet sent to retake Solomon
is beaten, but another one
is found behind it,
and must be destroyed as well.""",
43: """After destroying the fleet
sent to retake Solomon,
White Base nears the patrol line
from Granada to A Baoa Qu.

The enemy has massed its forces here.""",
44: """The operation to take A Baoa Qu,
Zeon's last line of defense,
has begun.

White Base
attacks alone from the rear.""",
45: """An enemy fleet is found
escaping from A Baoa Qu.

White Base sets out at once
to catch and destroy it.""",
46: """To outwit the enemy,
White Base has decided
to take Granada.

But the Zeon forces
have kept their strength in reserve.""",
47: """White Base has come
within reach of the Granada base.

Zeon's Space Assault Force
throws in every weapon it has
and waits for them.""",
48: """The Zeon forces have fallen back to Side 3.
With all the strength they have left,
they wait for the Federation.

Now the final battle
is about to begin.""",
}
