"""Shot list + on-screen labels for iwo/edit.py. S = To the Shores of Iwo Jima (times in /tmp/iwo/full/shores.mp4), N28 = NARA NPC-11028
(Marine tanks), SWAP/XRAY/ORBIT = studio Sherman renders. See edit.py for the row format."""
Z = dict(z=(1.0, 1.08))
PLAN = [
 # 1. hook
 ('0', 'S', 1004.6, dict(fx='flame', z=(1.05, 1.15), cx=0.7)),                 # flame tank firing from its barrel
 ('iwo01.l1', 'S', 846.5, {}),                                       # Marines climbing the rocks
 ('iwo01.l2', 'S', 1094.2, {}),                                      # Marines sitting, waiting
 ('iwo01.l3', 'S', 680.0, dict(fx='engine', z=(1.0, 1.12))),                      # a tank comes out of the dust
 ('iwo01.l4', 'ORBIT', 0.0, dict(fx='clank', sp=0.8)),
 ('iwo01.l5', 'S', 1005.5, dict(z=(1.0, 1.1), cx=0.7)),
 ('iwo01.l5:9', 'S', 1027.2, dict(fx='flame')),                                   # "fired" -> flame on the slope
 ('iwo01.l6', 'IMG', 0, dict(img='flame_tank_iwo.jpg', z=(1.0, 1.12), cx=0.6, fx='flame')),
 ('iwo01.l7', 'S', 1047.0, dict(fx='flame')),
 ('iwo01.l8', 'S', 1075.0, dict(fx='fire')),                                      # smoke over the burned ridge
 ('iwo01.l9', 'S', 80.0, dict(fx='surf', z=(1.0, 1.1))),                        # Suribachi from the sea
 ('iwo01.l10', 'S', 986.0, {}),                                      # Marine at a cave mouth
 ('iwo01.l10:19', 'S', 1000.1, dict(fx='far', sp=0.6)),                        # smoke out of the cave
 # 2. the island
 ('iwo02.l1', 'S', 61.0, dict(z=(1.0, 1.15))),                       # relief model of Iwo Jima
 ('iwo02.l1:16', 'S', 36.0, dict(z=(1.0, 1.1))),                     # globe
 ('iwo02.l2', 'S', 1176.0, dict(fx='planes')),                                      # P-51s on the Iwo airfield
 ('iwo02.l3', 'IMG', 0, dict(img='kuribayashi.jpg', z=(1.0, 1.1), cy=0.25)),                     # Suribachi over the airfield
 ('iwo02.l4', 'S', 433.0, {}),                                       # landing ships on the empty beach
 ('iwo02.l5', 'S', 459.0, {}),
 ('iwo02.l6', 'S', 987.0, dict(z=(1.1, 1.2))),
 ('iwo02.l7', 'S', 826.0, dict(z=(1.0, 1.1), cx=0.3)),               # bare rock and craters
 ('iwo02.l8', 'S', 66.0, dict(z=(1.0, 1.06))),                       # Warner cutaway of the tunnels
 ('iwo02.l9', 'IMG', 0, dict(img='cave_blast.jpg', z=(1.0, 1.1), cy=0.3, fx='boom')),                                       # blast in a cave mouth
 ('iwo02.l10', 'S', 615.0, dict(z=(1.0, 1.15))),                     # Suribachi
 ('iwo02.l11', 'S', 818.0, dict(fx='wind', cx=0.8)),
 ('iwo02.l12', 'S', 1151.5, {}),                                     # pile of Japanese helmets
 # 3. the landing
 ('iwo03.l1', 'S', 119.5, dict(fx='planes')),                                       # Corsairs
 ('iwo03.l1:7', 'S', 95.0, dict(fx='guns')),                                     # battleship firing
 ('iwo03.l2', 'S', 150.0, dict(fx='far', z=(1.0, 1.12))),                      # island under smoke
 ('iwo03.l3', 'S', 967.0, {}),
 ('iwo03.l4', 'S', 273.0, dict(fx='surf')),                                       # landing craft waves
 ('iwo03.l4:9', 'S', 305.0, dict(fx='surf')),
 ('iwo03.l5', 'S', 294.0, dict(fx='surf')),                                       # Marines in the boat
 ('iwo03.l6', 'S', 344.0, {}),                                       # crawling up the sand
 ('iwo03.l6:8', 'S', 396.0, {}),                                     # Marine jumps the terrace
 ('iwo03.l7', 'S', 377.5, dict(fx='engine')),                                       # tank on the terrace
 ('iwo03.l7:8', 'N52', 322.0, {}),
 ('iwo03.l8', 'S', 455.0, {}),
 ('iwo03.l9', 'S', 348.2, dict(fx='boom', sp=0.6)),                             # explosion behind the men
 ('iwo03.l9:7', 'S', 558.5, dict(fx='boom mg')),
 ('iwo03.l10', 'S', 368.0, dict(fx='far mg')),
 ('iwo03.l11', 'S', 478.0, {}),                                      # Marines in a hole, looking up
 # 4. the problem
 ('iwo04.l1', 'S', 986.0, {}),
 ('iwo04.l2', 'S', 703.0, dict(fx='engine')),                                       # Shermans in the rocks
 ('iwo04.l3', 'S', 1001.0, dict(sp=0.6, z=(1.1, 1.2))),
 ('iwo04.l4', 'S', 782.5, dict(fx='guns')),                                       # rocket truck
 ('iwo04.l5', 'S', 847.5, {}),
 ('iwo04.l6', 'S', 574.5, {}),                                       # flamethrower man
 ('iwo04.l7', 'N53', 546.5, {}),
 ('iwo04.l7:5', 'S', 603.5, dict(fx='flame')),                                       # short backpack flame
 ('iwo04.l8', 'IMG', 0, dict(img='flamethrower_iwo.jpg', z=(1.0, 1.12), cx=0.1, fx='mg')),
 ('iwo04.l9', 'S', 741.5, {}),
 ('iwo04.l10', 'S', 925.0, {}),
 ('iwo04.l11', 'S', 680.2, dict(hd=1, sp=0.55, z=(1.0, 1.08))),   # tank in the smoke (time in the HD scan; N28 379 was washed out)
 # 5. the machine
 ('iwo05.l1', 'ORBIT', 1.5, dict(sp=0.7)),
 ('iwo05.l2', 'S', 909.2, {}),                                       # hands on a gun breech
 ('iwo05.l3', 'SWAP', 0.0, dict(fx='swap', sp=0.55)),                           # barrel slides out
 ('iwo05.l4', 'SWAP', 2.4, dict(fx='swap', sp=0.55)),                           # flame gun slides in
 ('iwo05.l5', 'S', 1124.3, dict(z=(1.0, 1.1))),                      # a tank barrel up close
 ('iwo05.l6', 'XRAY', 0.0, dict(sp=0.7)),
 ('iwo05.l7', 'S', 912.0, dict(fx='clank')),
 ('iwo05.l8', 'S', 1012.0, dict(fx='flame', z=(1.0, 1.12), cx=0.6)),
 ('iwo05.l9', 'S', 1029.0, dict(fx='flame')),
 ('iwo05.l10', 'ORBIT', 3.0, dict(sp=0.7)),
 # 6. first fire
 ('iwo06.l1', 'S', 388.0, {}),
 ('iwo06.l2', 'S', 712.5, {}),
 ('iwo06.l3', 'S', 681.5, dict(fx='engine')),
 ('iwo06.l4', 'S', 688.0, dict(fx='engine')),
 ('iwo06.l5', 'N49', 268.0, dict(fx='guns')),
 ('iwo06.l6', 'S', 720.0, dict(fx='mg')),
 ('iwo06.l7', 'N49', 310.0, dict(fx='engine')),                                     # through the driver's vision slit
 ('iwo06.l7:11', 'S', 1037.5, dict(fx='flame', z=(1.05, 1.15))),
 ('iwo06.l8', 'S', 1048.0, dict(fx='flame')),
 ('iwo06.l9', 'S', 1065.0, dict(fx='fire')),
 ('iwo06.l10', 'S', 861.0, {}),
 # 7. the enemy answers
 ('iwo07.l1', 'S', 559.0, dict(fx='boom')),
 ('iwo07.l2', 'S', 830.0, dict(fx='guns', cx=0.2)),
 ('iwo07.l3', 'S', 653.0, {}),
 ('iwo07.l3:13', 'S', 659.0, {}),
 ('iwo07.l4', 'S', 951.0, dict(fx='far fire')),                                       # night fire
 ('iwo07.l5', 'N28', 397.0, {}),                                     # tank crewman
 ('iwo07.l6', 'S', 1128.2, {}),
 ('iwo07.l7', 'N52', 440.0, {}),
 ('iwo07.l8', 'N49', 617.0, {}),
 ('iwo07.l9', 'N52', 428.0, {}),                                      # wrecked vehicle on the beach
 ('iwo07.l10', 'N49', 328.0, dict(fx='engine')),
 # 8. the Meat Grinder
 ('iwo08.l1', 'S', 834.0, dict(fx='far', cx=0.6)),
 ('iwo08.l2', 'S', 851.0, {}),
 ('iwo08.l3', 'S', 895.5, {}),
 ('iwo08.l3:4', 'S', 970.0, {}),
 ('iwo08.l4', 'N28', 30.0, dict(fx='engine')),                                      # Marines and vehicles moving up
 ('iwo08.l5', 'S', 681.0, dict(fx='engine')),
 ('iwo08.l6', 'S', 898.5, {}),                                       # Marine on the field phone
 ('iwo08.l7', 'N49', 95.5, {}),
 ('iwo08.l8', 'S', 1052.0, dict(fx='flame')),
 ('iwo08.l8:7', 'S', 1008.0, dict(fx='flame')),
 ('iwo08.l9', 'S', 1105.0, dict(fx='surf')),
 ('iwo08.l10', 'S', 1097.0, dict(fx='surf')),
 # 9. the end
 ('iwo09.l1', 'S', 1090.5, {}),
 ('iwo09.l2', 'S', 952.0, dict(fx='mg')),
 ('iwo09.l2:8', 'S', 958.5, dict(fx='boom')),
 ('iwo09.l3', 'S', 1081.5, {}),
 ('iwo09.l4', 'S', 1160.0, {}),                                      # cemetery
 ('iwo09.l5', 'S', 881.5, {}),
 ('iwo09.l6', 'S', 961.0, dict(z=(1.0, 1.1))),
 ('iwo09.l7', 'S', 896.0, {}),
 ('iwo09.l8', 'S', 96.0, dict(fx='guns')),
 ('iwo09.l8:3', 'S', 490.0, dict(fx='planes')),
 ('iwo09.l8:5', 'S', 795.0, dict(fx='guns')),
 ('iwo09.l9', 'S', 1086.0, {}),
 ('iwo09.l10', 'S', 1014.0, dict(fx='flame', sp=0.7, z=(1.0, 1.15))),
 ('iwo09.l11', 'ORBIT', 2.0, dict(sp=0.6)),
 ('iwo09.l12', 'S', 1049.0, dict(fx='flame', sp=0.75, z=(1.0, 1.12))),
]
LABELS = [
 ('iwo01.l1', 4.5, 'Place', 'IWO JIMA  ·  FEBRUARY 1945'),
 ('iwo01.l9+0.3', 4.0, 'Big', 'THE TANK WITH NO CANNON'),
 ('iwo02.l1', 4.0, 'Place', 'IWO JIMA  ·  8 SQUARE MILES'),
 ('iwo02.l3:7', 4.5, 'Place', 'GEN. TADAMICHI KURIBAYASHI'),
 ('iwo02.l6', 3.5, 'Big', '21,000 MEN'),
 ('iwo02.l8:8', 3.5, 'Big', '11 MILES OF TUNNELS'),
 ('iwo03.l4', 4.5, 'Place', '19 FEBRUARY 1945  ·  D-DAY'),
 ('iwo03.l10:8', 3.5, 'Big', '2,420 MARINES HIT'),
 ('iwo04.l9:9', 3.2, 'Big', '92%'),
 ('iwo05.l1+1.0', 4.0, 'Place', 'NAVY SEABEES  ·  HAWAII'),
 ('iwo05.l3', 3.0, 'Place', 'CANNON OUT'),
 ('iwo05.l4', 3.0, 'Place', 'FLAMETHROWER IN'),
 ('iwo05.l6', 3.5, 'Place', 'FUEL + COMPRESSED AIR'),
 ('iwo05.l8:11', 3.5, 'Big', '100+ YARDS'),
 ('iwo06.l1', 3.5, 'Big', '8 FLAME TANKS'),
 ('iwo07.l9', 3.5, 'Big', '44 TANKS DESTROYED'),
 ('iwo08.l2', 4.0, 'Big', 'THE MEAT GRINDER'),
 ('iwo08.l3', 2.0, 'Place', 'HILL 382'),
 ('iwo08.l3:7', 2.0, 'Place', 'TURKEY KNOB'),
 ('iwo08.l3:14', 2.4, 'Place', 'THE AMPHITHEATER'),
 ('iwo08.l9:16', 3.5, 'Big', '10,000 GALLONS A DAY'),
 ('iwo09.l3', 4.0, 'Place', '26 MARCH 1945  ·  DAY 36'),
 ('iwo09.l4', 3.5, 'Big', '6,821 AMERICANS KILLED'),
 ('iwo09.l7:9', 4.0, 'Place', 'CAPT. FRANK CALDWELL  ·  26TH MARINES'),
 ('iwo09.l10', 9.0, 'Quote', '"In my view, it was the flame tank,\\Nmore than any other supporting arm,\\Nthat won this battle."'),
]
