"""Writes story/bank/topics.json: the topic bank for the automatic story reels.
Each line: kind | hook question | Wikipedia page with the facts | 3D hero object (search words for the model library)."""
import json
import os
import re

RAW = """
transport|Why are plane windows round?|De Havilland Comet|airliner
transport|Why do planes fly so high?|Cruise (aeronautics)|airliner
transport|How does a 400-tonne plane stay in the air?|Lift (force)|airliner wing
transport|Why do ships not sink?|Buoyancy|cargo ship
transport|How does a giant ship turn?|Rudder|cargo ship
transport|Why do trains have no steering wheel?|Flanged wheel|train
transport|How does a submarine dive and surface?|Ballast tank|submarine
transport|Why do helicopters need a tail rotor?|Tail rotor|helicopter
transport|How do brakes stop a car?|Disc brake|car wheel
transport|Why do race cars have wings?|Downforce|race car
transport|How does a jet engine work?|Turbofan|jet engine
transport|How do canal locks lift ships?|Lock (water navigation)|canal lock
transport|How did the Panama Canal cut a continent?|Panama Canal|canal lock
transport|How did one ship block the Suez Canal?|2021 Suez Canal obstruction|cargo ship
transport|Why do bicycles stay upright?|Bicycle and motorcycle dynamics|bicycle
transport|How does a hovercraft float?|Hovercraft|hovercraft
transport|How does an elevator stop from falling?|Elevator|elevator
transport|Why are runways numbered?|Runway|runway
transport|How do tunnel boring machines dig?|Tunnel boring machine|tunnel boring machine
transport|How does a maglev train float?|Maglev|train
transport|Why do tyres have grooves?|Tread|car wheel
transport|How does an aircraft carrier launch planes?|Aircraft catapult|aircraft carrier
transport|Why are ships painted red below the waterline?|Antifouling paint|cargo ship
transport|How do container ships carry 20,000 boxes?|Container ship|container ship
transport|What is inside a black box flight recorder?|Flight recorder|flight recorder
structures|How do skyscrapers survive earthquakes?|Tuned mass damper|skyscraper
structures|Why does Taipei 101 hide a giant ball?|Taipei 101|skyscraper
structures|How was the Burj Khalifa built so tall?|Burj Khalifa|skyscraper
structures|Why did the Tacoma Narrows Bridge twist apart?|Tacoma Narrows Bridge (1940)|suspension bridge
structures|How do suspension bridges hold up?|Suspension bridge|suspension bridge
structures|How do dams hold back a lake?|Arch dam|dam
structures|How does the Hoover Dam make power?|Hoover Dam|dam
structures|Why is the Leaning Tower of Pisa leaning?|Leaning Tower of Pisa|tower
structures|How were the pyramids built?|Great Pyramid of Giza|pyramid
structures|Why do bridges have gaps in the road?|Expansion joint|bridge
structures|How do they build bridges in deep water?|Caisson (engineering)|bridge
structures|How does the Channel Tunnel run under the sea?|Channel Tunnel|tunnel
structures|Why are manhole covers round?|Manhole cover|manhole
structures|How does a lighthouse light reach so far?|Fresnel lens|lighthouse
structures|How do cranes build themselves taller?|Tower crane|tower crane
structures|Why do power lines hum?|Overhead power line|power line
structures|How does a nuclear power plant boil water?|Nuclear power plant|cooling tower
structures|Why are cooling towers shaped like that?|Cooling tower|cooling tower
structures|How does the Thames Barrier stop floods?|Thames Barrier|flood barrier
structures|How did Dubai build islands in the sea?|Palm Jumeirah|island
structures|Why is Venice sinking?|Venice|city
structures|How does the Eiffel Tower grow in summer?|Eiffel Tower|tower
structures|How was the Golden Gate Bridge built?|Golden Gate Bridge|suspension bridge
structures|How does a wind turbine make electricity?|Wind turbine|wind turbine
structures|How deep is the deepest hole ever dug?|Kola Superdeep Borehole|drill
everyday|Why does a microwave heat food?|Microwave oven|microwave
everyday|How does a fridge make cold?|Refrigerator|fridge
everyday|Why do mirrors flip left and right?|Mirror|mirror
everyday|How does a zip work?|Zipper|zipper
everyday|Why are batteries different sizes?|List of battery sizes|battery
everyday|How does a touchscreen feel your finger?|Touchscreen|phone
everyday|How does a lock and key work?|Pin tumbler lock|lock
everyday|Why does ice float?|Ice|ice cube
everyday|How does a light bulb make light?|Incandescent light bulb|light bulb
everyday|How does an LED make light?|Light-emitting diode|light bulb
everyday|Why are QR codes square?|QR code|qr code
everyday|How does a pressure cooker cook faster?|Pressure cooking|pressure cooker
everyday|Why do kettles click off by themselves?|Bimetallic strip|kettle
everyday|How does a toilet flush?|Flush toilet|toilet
everyday|Why does a fan feel cool?|Wind chill|fan
everyday|How does an air conditioner move heat?|Air conditioning|air conditioner
everyday|How does a ballpoint pen work?|Ballpoint pen|pen
everyday|Why do keyboards use QWERTY?|QWERTY|keyboard
everyday|How does a camera lens focus?|Camera lens|camera
everyday|How does a smoke detector smell smoke?|Smoke detector|smoke detector
everyday|Why do power plugs look different in every country?|AC power plugs and sockets|plug
everyday|How does a vending machine know your coin?|Coin acceptor|coin
everyday|How does a barcode scanner read lines?|Barcode|barcode
everyday|Why is there a tiny pocket in jeans?|Jeans|jeans
everyday|Why do pencils have six sides?|Pencil|pencil
everyday|How does a thermos keep tea hot?|Vacuum flask|flask
everyday|How does a GPS know where you are?|Global Positioning System|satellite
everyday|How does a sewing machine make a stitch?|Lockstitch|sewing machine
everyday|How does a mechanical watch keep time?|Mechanical watch|watch
everyday|Why does a matchstick light?|Match|matchstick
food|How is chocolate made from a bean?|Cocoa bean|cocoa pod
food|Why does popcorn pop?|Popcorn|popcorn
food|How do they get salt from the sea?|Sea salt|salt pan
food|How is sugar made from cane?|Sugarcane|sugarcane
food|Why does bread rise?|Leavening agent|bread
food|How does instant coffee get instant?|Instant coffee|coffee
food|How are tea bags made?|Tea bag|tea bag
food|Why does a fizzy drink fizz?|Carbonated water|soda can
food|How is a cricket ball made?|Cricket ball|cricket ball
food|How does a can keep food for years?|Canning|tin can
earth|Why is the sea salty?|Seawater|ocean
earth|How do volcanoes erupt?|Volcano|volcano
earth|Why do earthquakes happen?|Earthquake|fault
earth|How does a tsunami cross an ocean?|Tsunami|wave
earth|Why is the Dead Sea so salty?|Dead Sea|lake
earth|What happened to the Aral Sea?|Aral Sea|lake
earth|How do hurricanes spin?|Tropical cyclone|hurricane
earth|Why is the sky blue?|Rayleigh scattering|sky
earth|How do glaciers move?|Glacier|glacier
earth|How are caves formed?|Cave|cave
earth|Why does lightning zigzag?|Lightning|lightning
earth|How does a river carve a canyon?|Grand Canyon|canyon
earth|How do icebergs float?|Iceberg|iceberg
earth|Why does Mount Everest keep growing?|Mount Everest|mountain
earth|How deep is the ocean?|Challenger Deep|ocean
earth|Why do deserts get cold at night?|Desert|desert
earth|How do sand dunes move?|Dune|dune
earth|How does a geyser shoot water?|Geyser|geyser
space|How does the ISS stay up?|International Space Station|space station
space|Why don't satellites fall down?|Orbit|satellite
space|How does a rocket reach orbit?|Rocket|rocket
space|How do astronauts get back to Earth?|Atmospheric entry|capsule
space|Why does the Moon show one face?|Tidal locking|moon
space|How big is the Sun really?|Sun|sun
space|How did Voyager leave the solar system?|Voyager 1|space probe
space|How does a space telescope see the past?|James Webb Space Telescope|telescope
space|How do rockets land themselves?|Falcon 9|rocket
space|What is inside Saturn's rings?|Rings of Saturn|planet
space|How did Apollo 13 get home?|Apollo 13|capsule
space|Why is Mars red?|Mars|planet
history|How did the Titanic sink?|Titanic|ship
history|Why did the Hindenburg burn?|Hindenburg disaster|airship
history|How did the Mary Rose sink?|Mary Rose|ship
history|How did the Vasa sink on its first trip?|Vasa (ship)|ship
history|How did Apollo 11 land on the Moon?|Apollo Lunar Module|lunar module
history|How was the first telephone call made?|Telephone|telephone
history|How did the Wright brothers fly first?|Wright Flyer|biplane
history|How was the first car built?|Benz Patent-Motorwagen|car
history|How did the Concorde fly so fast?|Concorde|airliner
history|Why was Concorde retired?|Air France Flight 4590|airliner
history|How did the Great Wall get built?|Great Wall of China|wall
history|How was the Statue of Liberty shipped?|Statue of Liberty|statue
history|How did the Colosseum flood for sea battles?|Colosseum|colosseum
history|How did Big Ben's clock keep time?|Big Ben|clock tower
machines|How does an escalator work?|Escalator|escalator
machines|How does a printer put ink on paper?|Inkjet printing|printer
machines|How does a hard drive store data?|Hard disk drive|hard drive
machines|How does a car engine work?|Four-stroke engine|engine
machines|How does an electric motor spin?|Electric motor|motor
machines|How does a solar panel make power?|Solar cell|solar panel
machines|How does a nuclear submarine stay underwater for months?|Nuclear submarine|submarine
machines|How does an X-ray see inside you?|X-ray|x-ray machine
machines|How does a 3D printer build things?|3D printing|3d printer
machines|How does a drone hover?|Quadcopter|drone
machines|How does a parachute slow you down?|Parachute|parachute
machines|How does a fire extinguisher work?|Fire extinguisher|fire extinguisher
machines|How does a dishwasher clean?|Dishwasher|dishwasher
machines|How does a washing machine spin dry clothes?|Washing machine|washing machine
machines|How does a metal detector find metal?|Metal detector|metal detector
machines|How do noise-cancelling headphones work?|Active noise control|headphones
machines|How does a lift bridge open?|Bascule bridge|bridge
machines|How does Tower Bridge open?|Tower Bridge|bridge
"""


def main():
    out = []
    for line in RAW.strip().splitlines():
        kind, q, wiki, hero = [x.strip() for x in line.split("|")]
        tid = re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-")[:48]
        out.append({"id": tid, "kind": kind, "q": q, "wiki": wiki, "hero": hero})
    path = os.path.join(os.path.dirname(__file__), "topics.json")
    json.dump(out, open(path, "w"), indent=1)
    print(len(out), "topics")


if __name__ == "__main__":
    main()
