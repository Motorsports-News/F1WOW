"""Written stories for the driver, team and hub pages.

Edit the text here, then run:  python scripts/profile-stories.py
Each story goes between <!-- STORY:START --> and <!-- STORY:END --> on its page, below the tables.
Every number was checked against data/api/2026 (official results) and a second source for career history.
Text names its season, so it stays true when the next season starts. Each item: (heading, [paragraphs]).
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DRIVERS = {
'ocon': [
 ('From the family caravan to a Grand Prix win', [
  "Esteban Ocon was born in Évreux, Normandy. His father ran a garage, and his parents sold the family home to pay for his karting. He repaid them in 2014 by winning the European Formula 3 title ahead of Max Verstappen, then added the GP3 crown a year later.",
  "He reached Formula 1 with Manor at the 2016 Belgian Grand Prix and later raced for Force India, Renault, Alpine and Haas. His one victory came for Alpine in Hungary in 2021, and he has four podiums in all."]),
 ('The 2026 season', [
  "Ocon scored seven points for Haas: one in Japan, two in Monaco and four for eighth place in Azerbaijan, his best result of the year. Team-mate <a href=\"driver-bearman.html\">Oliver Bearman</a> out-qualified him 13 times to 4.",
  "The United States Grand Prix was his last race of the season. Ryo Hirakawa took over the car in Mexico City and Rafael Câmara drove it for the final four rounds. See how the team finished on our <a href=\"team-haas.html\">Haas page</a>."])],
'bortoleto': [
 ('Two titles in two years', [
  "Gabriel Bortoleto, from Osasco near São Paulo, won the Formula 3 title in 2023 and the Formula 2 title in 2024, each at the first attempt. At Monza in 2024 he won the Formula 2 feature race after starting last. Fernando Alonso is his mentor as well as a rival on the grid.",
  "He joined Sauber in 2025 and stayed when the team became <a href=\"team-audi.html\">Audi</a> for 2026."]),
 ('The 2026 season', [
  "Bortoleto gave Audi its first Formula 1 points, with ninth place in the opening race in Australia. A week later in China he could not start. He then went without a point until Silverstone, where he finished eighth, and repeated that result in Belgium and Mexico City.",
  "He ended the year 14th with 15 points, one more than <a href=\"driver-hulkenberg.html\">Nico Hülkenberg</a>, even though Hülkenberg was ahead in qualifying 13 times to 10."])],
'hulkenberg': [
 ('The long wait for a podium', [
  "Nico Hülkenberg won several titles on the way up, including the GP2 title in his first season. He took pole position in Brazil in 2010, his first year in Formula 1, and won the 24 Hours of Le Mans with Porsche in 2015.",
  "A Formula 1 podium took far longer. It came at Silverstone in 2025, in his 239th start, which is the longest wait in the sport's history. He also holds the record for the most starts without a win: 272 at the end of 2026."]),
 ('The 2026 season', [
  "His year with <a href=\"team-audi.html\">Audi</a> began badly, with a technical problem that kept him out of the race in Australia. His first points came in Hungary, in round 11. Eighth places in the Netherlands and Singapore were his best results.",
  "In Brazil he started fourth but slipped to tenth. He finished 15th in the championship with 14 points, one behind team-mate <a href=\"driver-bortoleto.html\">Gabriel Bortoleto</a>."])],
'sainz': [
 ('Four wins with Ferrari, then Williams', [
  "Carlos Sainz grew up in Madrid as the son of a two-time World Rally champion of the same name. He entered Formula 1 with Toro Rosso in 2015, alongside Max Verstappen, and has since driven for Renault, McLaren, Ferrari and <a href=\"team-williams.html\">Williams</a>.",
  "All four of his wins came with Ferrari: Britain in 2022, Singapore in 2023, and Australia and Mexico City in 2024. When Lewis Hamilton took his Ferrari seat he moved to Williams, and reached the podium in Azerbaijan and Qatar in 2025."]),
 ('The 2026 season', [
  "The new rules were not kind to Williams. Sainz scored in five races and finished 16th with 11 of the team's 16 points. His best drive was in Las Vegas, where he climbed from 20th on the grid to eighth.",
  "He was clearly the quicker Williams driver over one lap, ahead of <a href=\"driver-albon.html\">Alexander Albon</a> 18 times to 4 in qualifying."])],
'stroll': [
 ('Podium at 18, pole in the rain', [
  "Lance Stroll, from Montreal, won the European Formula 3 title in 2016 and was racing for Williams in Formula 1 a few months later. At 18 he finished third in Azerbaijan, one of the youngest podium finishers the sport has seen.",
  "His other two podiums and his only pole position all came in 2020 with Racing Point, the pole on a soaked track in Turkey. That team, owned by his father Lawrence, became <a href=\"team-aston_martin.html\">Aston Martin</a> in 2021."]),
 ('The 2026 season', [
  "It was a year to forget. Aston Martin's first season with Honda engines was full of breakdowns, and Stroll retired from 15 of the 23 races, more than any other driver. He did not score a point and finished 22nd in the standings.",
  "<a href=\"driver-alonso.html\">Fernando Alonso</a> was ahead in qualifying 19 times to 2. Stroll's best Saturday came at Sepang, where he qualified 14th."])],
'albon': [
 ('Dropped, then rebuilt', [
  "Alexander Albon was born in London and races under the flag of Thailand, his mother's home country. Red Bull promoted him after only 12 Formula 1 races in 2019. In 2020 he became the first Thai driver to stand on a Formula 1 podium, in Tuscany, and did it again in Bahrain.",
  "He lost that seat at the end of 2020, spent a year out of Formula 1 racing and came back with <a href=\"team-williams.html\">Williams</a> in 2022. By 2025 he was eighth in the championship."]),
 ('The 2026 season', [
  "The step back in 2026 was steep. Albon scored in only two races: one point in Miami and four for eighth place in Monaco. He retired seven times and twice failed to start, in China and Las Vegas.",
  "He finished 19th with five points. Team-mate <a href=\"driver-sainz.html\">Carlos Sainz</a> had 11 and led their qualifying contest 18 to 4."])],
'arvid_lindblad': [
 ('The newest Red Bull graduate', [
  "Arvid Lindblad was born in Surrey to a Swedish father and a British Indian mother. He joined the Red Bull junior programme in 2021 and became the youngest race winner in Formula 2 history in 2025.",
  "He was 18 when he made his Formula 1 debut for <a href=\"team-rb.html\">Racing Bulls</a> in Australia in 2026, and the only driver who began that season as a newcomer."]),
 ('The 2026 season', [
  "Lindblad finished eighth on his debut, for four points. His best result was sixth in Monaco, from 15th on the grid. In Las Vegas he qualified sixth, his best Saturday of the year.",
  "The ending was rough, with four retirements in the last five races. He was still 11th in the championship with 38 points, and level with <a href=\"driver-lawson.html\">Liam Lawson</a> in qualifying at 10 each. Racing Bulls has confirmed both drivers for 2027."])],
'colapinto': [
 ("Argentina's return to the grid", [
  "When Franco Colapinto stepped into a Williams at Monza in 2024, he was the first Argentine driver in Formula 1 since Gastón Mazzacane in 2001. He scored points in only his second race, in Azerbaijan.",
  "He joined <a href=\"team-alpine.html\">Alpine</a> as reserve driver in 2025, and replaced Jack Doohan after six races."]),
 ('The 2026 season', [
  "His first full season from the opening round was his best so far. After a 2025 without a point, he scored in nine races, with sixth place in Canada and again in Las Vegas. At Silverstone he came from 19th on the grid to finish ninth.",
  "He was 12th in the championship with 35 points. <a href=\"driver-gasly.html\">Pierre Gasly</a> had 54 and led their qualifying contest 18 to 5, so Saturdays are where Colapinto has most to gain. Alpine has confirmed him for 2027."])],
'gasly': [
 ('Monza, twice', [
  "Pierre Gasly was born in Rouen and joined Red Bull's junior team in 2014. Red Bull promoted him to its main team in 2019 and sent him back after 12 races. His answer was a podium in Brazil that year and a famous win at Monza in 2020 with AlphaTauri.",
  "He has driven for <a href=\"team-alpine.html\">Alpine</a> since 2023 and has five podiums in all."]),
 ('The 2026 season', [
  "Monza gave him another first in 2026: his first pole position, and the first for Alpine under that name. No French driver had been on pole since Jean Alesi at the same track in 1997. Gasly finished that race seventh.",
  "His best result was fifth in Las Vegas. He scored in 12 Grands Prix, finished tenth in the championship with 54 points and was ahead of <a href=\"driver-colapinto.html\">Franco Colapinto</a> in qualifying 18 times to 5."])],
'perez': [
 ('Six wins, and a record wait for the first', [
  "Sergio Pérez, from Guadalajara, made his debut for Sauber in 2011. His first win came in the Sakhir Grand Prix of 2020, in his 190th start, after he had been last at the end of the opening lap. Nobody has started more races before winning one.",
  "Five more wins followed with Red Bull, where he finished second to Max Verstappen in the 2023 championship. He left at the end of 2024 and spent a year away from racing in Formula 1."]),
 ('The 2026 season', [
  "He came back as one of the first two drivers of <a href=\"team-cadillac.html\">Cadillac</a>, a completely new team. Points were out of reach all year, as they were for <a href=\"driver-bottas.html\">Valtteri Bottas</a> in the other car.",
  "Between the two, Pérez had a small edge in qualifying, 12 to 11, and the more reliable season: six retirements against 11 for Bottas."])],
'bearman': [
 ('Ferrari called, and he was ready', [
  "Oliver Bearman, from Chelmsford in Essex, won the Italian and German Formula 4 titles in the same year, 2021. His big break came in March 2024. Carlos Sainz fell ill in Saudi Arabia, and Bearman, aged 18, became the youngest driver to race for Ferrari in Formula 1. He finished seventh.",
  "<a href=\"team-haas.html\">Haas</a> gave him a full-time seat for 2025."]),
 ('The 2026 season', [
  "Bearman started 2026 at full speed, with seventh place in Australia and fifth in China. Those two weekends brought 17 of his 24 points. After Canada he scored in only two more Grands Prix, Azerbaijan and Abu Dhabi, plus the Sprint in Singapore.",
  "He still scored 24 of the team's 32 points and finished 13th in the championship. He beat <a href=\"driver-ocon.html\">Esteban Ocon</a> in qualifying 13 times to 4."])],
'bottas': [
 ('Ten wins beside Hamilton', [
  "Valtteri Bottas comes from Nastola in Finland and entered Formula 1 with Williams in 2013. In 2017 he replaced the retired champion Nico Rosberg at Mercedes. Over five seasons there he won ten races and took 20 pole positions.",
  "He finished second to Lewis Hamilton in 2019 and 2020, and helped Mercedes win five constructors' titles in a row. He later drove for Alfa Romeo and Sauber, then returned to Mercedes as reserve driver in 2025."]),
 ('The 2026 season', [
  "<a href=\"team-cadillac.html\">Cadillac</a> chose two experienced drivers for its first season, and he was one of them. The results were thin. Bottas retired 11 times, did not start in Brazil and scored no points.",
  "<a href=\"driver-perez.html\">Sergio Pérez</a> was narrowly ahead in qualifying, 12 to 11. Bottas's best grid position was 16th, at Monza."])],
'lawson': [
 ('Two races, then back again', [
  "Liam Lawson was born in Hastings, New Zealand, and his parents sold their house to fund his racing. He first raced in Formula 1 in 2023, when Daniel Ricciardo was injured, and scored points in Singapore.",
  "Red Bull gave him the seat beside Max Verstappen for 2025 and took it away after two races. He went back to <a href=\"team-rb.html\">Racing Bulls</a> and rebuilt his season there."]),
 ('The 2026 season', [
  "Lawson was one of the most consistent drivers of 2026. He scored in 16 of the 23 Grands Prix and retired only once, in Miami. His best result was fifth in Monaco. In Mexico City he started last and finished seventh.",
  "When <a href=\"driver-hadjar.html\">Isack Hadjar</a> was injured, Red Bull called on him again for three races, and he scored 14 points for the senior team. He finished ninth in the championship with 91."])],
'hadjar': [
 ('From a formation-lap crash to pole position', [
  "Isack Hadjar was born in Paris to an Algerian family of scientists and was named after Isaac Newton. His Formula 1 career began as badly as possible: he crashed on the formation lap in Australia in 2025. By August he was on the podium in the Netherlands with Racing Bulls.",
  "That season earned him the <a href=\"team-red_bull.html\">Red Bull</a> seat beside <a href=\"driver-max_verstappen.html\">Max Verstappen</a> for 2026."]),
 ('The 2026 season', [
  "Hadjar finished third in Monaco, Azerbaijan and Brazil. In Belgium he climbed from 21st on the grid to sixth. He missed the Dutch, Italian and Spanish races with a wrist injury from training.",
  "At the last round in Abu Dhabi he took his first pole position, then finished eighth. We told that story in <a href=\"hadjar-maiden-pole-abu-dhabi-gp-2026.html\">our qualifying report</a>. He was eighth in the championship with 130 points."])],
}

TEAMS = {
'williams': [
 ('A family team with nine titles', [
  "Frank Williams and Patrick Head founded the team in 1977. It won its first race at Silverstone two years later, and between 1980 and 1997 it took nine constructors' titles and seven drivers' titles, with champions such as Nigel Mansell, Alain Prost and Damon Hill.",
  "Williams has 114 race wins, the most recent in Spain in 2012. The family sold the team to Dorilton Capital in 2020. It is still based in Grove, Oxfordshire, and uses Mercedes engines."]),
 ('The 2026 season', [
  "The year went wrong before it began, when a late car made the team miss the pre-season shakedown. Williams scored in six Grands Prix and finished ninth with 16 points.",
  "<a href=\"driver-sainz.html\">Carlos Sainz</a> scored 11 of them and <a href=\"driver-albon.html\">Alexander Albon</a> five. The best results were two eighth places, by Albon in Monaco and by Sainz in Las Vegas."])],
'alpine': [
 ('One factory, many names', [
  "Alpine is the newest name for a team that has been racing since 1981. It started as Toleman, won titles with Michael Schumacher as Benetton and with Fernando Alonso as Renault, and later raced as Lotus. The factory is in Enstone, Oxfordshire.",
  "As Alpine, its name since 2021, it has one win: Esteban Ocon in Hungary that same year. Renault stopped making Formula 1 engines after 2025, so the team now uses Mercedes power."]),
 ('The 2026 season', [
  "Alpine finished sixth with 89 points and scored in 15 of the 23 Grands Prix. The high point came at Monza, where <a href=\"driver-gasly.html\">Pierre Gasly</a> took the first pole position in the team's Alpine years.",
  "Its best race was Las Vegas, with Gasly fifth and <a href=\"driver-colapinto.html\">Franco Colapinto</a> sixth for 18 points. Gasly scored 54 points over the season and Colapinto 35. Both stay for 2027."])],
'cadillac': [
 ('The eleventh team', [
  "Cadillac is the Formula 1 project of General Motors and TWG Motorsports. It joined in 2026 as the first completely new team since Haas ten years earlier, and took the grid from 20 cars to 22.",
  "The work is split between the United States and a British base at Silverstone. For now the cars use Ferrari engines. General Motors expects to build its own from 2030."]),
 ('The 2026 season', [
  "Cadillac chose experience over youth: <a href=\"driver-perez.html\">Sergio Pérez</a> and <a href=\"driver-bottas.html\">Valtteri Bottas</a> had 16 Grand Prix wins between them. Even so, it was the only team that did not score a point.",
  "Reliability was part of the problem, with 17 retirements across the two cars. There was a change at the top too: <a href=\"budkowski-cadillac-team-principal-2026.html\">Marcin Budkowski replaced Graeme Lowdon</a> as team principal in August. Both drivers are under contract for 2027."])],
'aston_martin': [
 ('From Jordan to Aston Martin', [
  "The Silverstone team began life as Jordan in 1991 and raced as Midland, Spyker, Force India and Racing Point before Lawrence Stroll gave it the Aston Martin name in 2021. The car maker itself had tried Formula 1 once before, in 1959 and 1960, without scoring.",
  "Adrian Newey, who designed title-winning cars at Williams, McLaren and Red Bull, joined in March 2025. Honda became its engine partner in 2026."]),
 ('The 2026 season', [
  "Hopes were high and the result was painful. Vibrations from the new car were so strong at the start of the year that the team limited how many laps its drivers could do in a row. In China they <a href=\"alonso-vibrations-retirement.html\">forced Alonso to stop</a>.",
  "The cars retired 24 times in 23 races. <a href=\"driver-alonso.html\">Fernando Alonso</a> scored all seven points, four of them for eighth place in the rain at Sepang, and <a href=\"driver-stroll.html\">Lance Stroll</a> scored none. Aston Martin finished tenth."])],
'haas': [
 ('The small American team', [
  "Gene Haas, who also owns a NASCAR team, brought Haas into Formula 1 in 2016. It scored on its debut, when Romain Grosjean finished sixth in Australia. Its best season was 2018, when it came fifth.",
  "The headquarters are in Kannapolis, North Carolina, with a base in Banbury, England, and a design office in Maranello. The engines come from Ferrari. Haas has one pole position, by Kevin Magnussen in Brazil in 2022, and is still waiting for its first podium."]),
 ('The 2026 season', [
  "Haas scored 17 points in the first two weekends and only 15 in the other 21. It still finished seventh, three points ahead of Audi.",
  "<a href=\"driver-bearman.html\">Oliver Bearman</a> scored 24 of the 32. The other seat changed hands late in the year. <a href=\"driver-ocon.html\">Esteban Ocon</a> drove until Austin, reserve driver Ryo Hirakawa scored a point in his only race in Mexico City, and Rafael Câmara raced the last four rounds."])],
'audi': [
 ('Sauber becomes a works team', [
  "Audi came to Formula 1 in 2026 by buying Sauber, a Swiss team that had been on the grid since 1993. The chassis is still made in Hinwil, and Audi builds its own engine in Bavaria. At the launch it said it wants to fight for championships by 2030.",
  "Before the Second World War its predecessor, Auto Union, raced in Grands Prix."]),
 ('The 2026 season', [
  "<a href=\"driver-bortoleto.html\">Gabriel Bortoleto</a> scored in Audi's very first race, with ninth in Australia. Then came seven races without a point, until he finished eighth at Silverstone.",
  "From there the car improved, and <a href=\"driver-hulkenberg.html\">Nico Hülkenberg</a> added points in Hungary, the Netherlands, Madrid, Singapore and Brazil. Audi finished eighth with 29 points: 15 for Bortoleto and 14 for Hülkenberg. The team is led by Mattia Binotto, the former Ferrari boss."])],
'rb': [
 ("Red Bull's school for drivers", [
  "This team from Faenza in Italy started as Minardi. Red Bull bought it, renamed it Toro Rosso in 2006 and used it to train young drivers. Sebastian Vettel and Max Verstappen both came through here. It became AlphaTauri in 2020, RB in 2024 and Racing Bulls in 2025.",
  "It has won twice, both times at Monza: Vettel in 2008 and <a href=\"driver-gasly.html\">Pierre Gasly</a> in 2020."]),
 ('The 2026 season', [
  "Racing Bulls was the best of the rest in 2026: fifth with 116 points, 27 ahead of Alpine. It scored in 19 of the 23 Grands Prix. Its biggest day was Monaco, where <a href=\"driver-lawson.html\">Liam Lawson</a> finished fifth and <a href=\"driver-arvid_lindblad.html\">Arvid Lindblad</a> sixth.",
  "Lawson scored 77 points for the team, Lindblad 38 and Yuki Tsunoda one. Tsunoda filled in for three races while Lawson was on loan to Red Bull. Lawson and Lindblad both stay for 2027."])],
'mclaren': [
 ('Sixty years on the grid', [
  "Bruce McLaren, a racing driver from New Zealand, founded the team in 1963 and drove its first Grand Prix car in Monaco in 1966. Only Ferrari has been around longer. McLaren has won ten constructors' titles and 13 drivers' titles, with champions from Emerson Fittipaldi and Ayrton Senna to Lewis Hamilton and <a href=\"driver-norris.html\">Lando Norris</a>.",
  "The team is based in Woking, Surrey, and uses Mercedes engines. In 2025 it won both championships."]),
 ('The 2026 season', [
  "Defending two titles under new rules proved too much. McLaren won three races, all with Norris: Hungary, the Netherlands and Brazil. It finished fourth with 484 points, one fewer than Red Bull.",
  "Norris scored 284 points and <a href=\"driver-piastri.html\">Oscar Piastri</a> 200. The start was the costly part. In China neither car took the start. From the Dutch race onwards, only Mercedes and Red Bull scored more points in Grands Prix."])],
'mercedes': [
 ('The Silver Arrows', [
  "Mercedes won the drivers' title with Juan Manuel Fangio in 1954 and 1955, then left the sport. The modern team began in 2010, when Mercedes bought the champion Brawn team in Brackley. From 2014 to 2021 it won eight constructors' titles in a row, a record.",
  "The engines are built nearby in Brixworth, and McLaren, Williams and Alpine use them too. By the end of 2026 the team had 144 race wins."]),
 ('The 2026 season', [
  "The new rules brought Mercedes back to the top. It won 13 of the 23 races, scored in every one of them and took the constructors' title with 736 points, 191 more than Ferrari.",
  "<a href=\"driver-antonelli.html\">Kimi Antonelli</a> won ten races and the championship in his second season. <a href=\"driver-russell.html\">George Russell</a> won three and finished third. Our <a href=\"f1-2026-season-review-antonelli-title-in-numbers.html\">season review</a> tells the full story in numbers."])],
'ferrari': [
 ('The only team that never left', [
  "Ferrari is the one team that has raced in every Formula 1 season since the championship began in 1950. It holds the records for constructors' titles, with 16, and drivers' titles, with 15. Michael Schumacher won five of those in a row from 2000 to 2004.",
  "The wait since then is long. The last drivers' title was Kimi Räikkönen's in 2007, and the last constructors' title came in 2008. Ferrari also supplies engines to Haas and Cadillac."]),
 ('The 2026 season', [
  "Ferrari finished second with 545 points and scored in every race. It won twice: <a href=\"driver-hamilton.html\">Lewis Hamilton</a> in Barcelona and <a href=\"driver-leclerc.html\">Charles Leclerc</a> at Silverstone.",
  "The two drivers were close all year, 283 points for Hamilton and 262 for Leclerc, who still has <a href=\"leclerc-20-pole-club-only-non-champion.html\">more poles than any other driver without a title</a>. But the team scored more in the first 11 Grands Prix than in the 12 that followed, and it ended 191 points behind Mercedes. Both drivers stay for 2027."])],
'red_bull': [
 ('From drinks company to champions', [
  "Red Bull bought the Jaguar team at the end of 2004 and first raced in 2005. With Sebastian Vettel it won both titles four years in a row, from 2010 to 2013. With <a href=\"driver-max_verstappen.html\">Max Verstappen</a> it added four drivers' titles from 2021 to 2024, and two more constructors' titles.",
  "It is based in Milton Keynes and had 135 race wins at the end of 2026. Laurent Mekies has led the team since Christian Horner left in 2025."]),
 ('The 2026 season', [
  "This was the first year of Red Bull's own engine, developed with Ford. It took time. Verstappen won five races, and all of them came in the second half of the season. The team finished third with 485 points, just one more than McLaren.",
  "Verstappen scored 341 points and <a href=\"driver-hadjar.html\">Isack Hadjar</a> 130. <a href=\"driver-lawson.html\">Liam Lawson</a> added 14 in the three races Hadjar missed through injury. The third place was decided on the last day, as our <a href=\"abu-dhabi-gp-2026-race-report-verstappen-red-bull-third.html\">Abu Dhabi report</a> explains."])],
}

HUBS = {
'championship': [
 ('How Formula 1 points work', [
  "The top ten in a full-length Grand Prix score points: 25 for the winner, then 18, 15, 12, 10, 8, 6, 4, 2 and 1. At some weekends there is also a shorter race on Saturday, the Sprint, where the top eight score from 8 points down to 1. The extra point for the fastest lap was dropped after 2024.",
  "Each driver's points count towards the drivers' championship. Both cars' points are added together for the constructors' championship, and a stand-in driver's points stay with the team. That is why a team can finish high without having the best single driver.",
  "If two drivers or teams finish level, the one with more race wins is ahead. If the wins are equal too, second places are compared, then thirds, and so on. This is called countback. To test your own results, use the <a href=\"championship-calculator.html\">title calculator</a>, or compare two drivers in the <a href=\"compare.html\">head-to-head tool</a>."])],
'race-hub': [
 ('How a race weekend works', [
  "A normal weekend has three practice sessions, two on the first day and one on the second. Teams use them to set up the car and learn how the tyres behave. Qualifying follows on the second day and decides the starting order. The slowest cars drop out in two steps, and the last ten fight for pole position. The Grand Prix is on the third day.",
  "A Sprint weekend has only one practice session. The first day also has qualifying for the Sprint. The second day has the Sprint itself, a race of about 100 km, and then qualifying for the Grand Prix.",
  "In 2027 a Grand Prix runs for just over 290 km, down from 305 km in 2026. Monaco is shorter, at about 260 km. See every date in our <a href=\"calendar.html\">calendar</a>, or find out <a href=\"how-to-watch-f1.html\">how to watch</a> in your country. Fans in India have <a href=\"how-to-watch-f1-india.html\">their own guide</a>."])],
'teams': [
 ('Who builds what', [
  "Every Formula 1 team must design its own car and enters two of them. The engine can be bought from someone else. In 2026 there were five engine makers for 11 teams. Mercedes supplied its own team, McLaren, Williams and Alpine. Ferrari supplied itself, Haas and Cadillac. Red Bull's engine, developed with Ford, powered both Red Bull and Racing Bulls. Honda worked only with Aston Martin, and Audi built its own.",
  "The final order matters beyond the trophy. Prize money depends on it, and the lower a team finishes, the more wind tunnel time it is given for the next car. Engine rules change again in 2027, and <a href=\"f1-2027-engine-rules-explained.html\">our guide</a> explains how. Open a team above for its history and its season."])],
'drivers': [
 ('What you will find here', [
  "Each driver page has the season race by race, a chart of the points scored and the story of that driver's career. A driver's number is a personal choice and usually stays for a whole career, but the reigning champion may use number 1.",
  "Three more drivers raced in 2026 as stand-ins. Yuki Tsunoda stood in at Racing Bulls for three races. Ryo Hirakawa and then Rafael Câmara took over a Haas at the end of the year. The <a href=\"championship.html\">standings</a> include everyone who raced."])],
}


def block(story, indent=12):
    pad = ' ' * indent
    out = [pad + '<!-- STORY:START (scripts/profile-stories.py) -->']
    for head, paras in story:
        out.append(f'{pad}<h2 class="profile-subhead">{head}</h2>')
        out += [f'{pad}<p>{p}</p>' for p in paras]
    return '\n'.join(out + [pad + '<!-- STORY:END -->']) + '\n'


def place(page, story, anchor, hub=False):
    path = os.path.join(ROOT, page)
    with open(path, encoding='utf-8', newline='') as f:
        raw = f.read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    s = raw.replace('\r\n', '\n')
    s = re.sub(r'(?: *<section class="hub-story">\n)? *<!-- STORY:START.*?<!-- STORY:END -->\n(?: *</section>\n)?', '', s, flags=re.S)
    text = block(story)
    if hub:
        text = '            <section class="hub-story">\n' + text + '            </section>\n'
    if s.count(anchor) != 1:
        sys.exit(f'{page}: expected the anchor once, found {s.count(anchor)}')
    new = s.replace(anchor, text + anchor).replace('\n', nl)
    if new != raw:
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(new)
    return new != raw


def main():
    n = 0
    for k, st in DRIVERS.items():
        n += place(f'driver-{k}.html', st, '            <div class="profile-links">\n')
    for k, st in TEAMS.items():
        n += place(f'team-{k}.html', st, '            <div class="profile-links">\n')
    for k, st in HUBS.items():
        n += place(f'{k}.html', st, '        </div>\n    </main>\n', hub=True)
    print(f'stories: {len(DRIVERS)} drivers, {len(TEAMS)} teams, {len(HUBS)} hubs; {n} pages changed')


if __name__ == '__main__':
    main()
