# tunnels: name, kind (0 road 1 rail 2 metro 3 water), lon, lat, km, status, year, share bored, text, source key
S={ 'pib':['India’s tunnels: Press Information Bureau, January 2026','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2214471'],
 'rail':['Rail tunnels by length: Wikipedia, December 2026','https://en.wikipedia.org/wiki/List_of_rail_tunnels_in_India_by_length'],
 'atal':['Atal Tunnel: Wikipedia','https://en.wikipedia.org/wiki/Atal_Tunnel'],
 'chen':['Dr. Syama Prasad Mookerjee Tunnel: Wikipedia','https://en.wikipedia.org/wiki/Dr._Syama_Prasad_Mookerjee_Tunnel'],
 'bani':['Banihal Qazigund Road Tunnel: Wikipedia','https://en.wikipedia.org/wiki/Banihal_Qazigund_Road_Tunnel'],
 'sela':['Sela Tunnel: Wikipedia','https://en.wikipedia.org/wiki/Sela_Tunnel'],
 'jawa':['Jawahar Tunnel: Wikipedia','https://en.wikipedia.org/wiki/Jawahar_Tunnel'],
 'kuth':['Kuthiran Tunnel: Wikipedia','https://en.wikipedia.org/wiki/Kuthiran_Tunnel'],
 'miss':['Mumbai–Pune missing link: Press Trust of India in ThePrint, 1 May 2026','https://theprint.in/india/missing-link-project-on-mumbai-pune-expressway-opens-will-act-as-economic-multiplier-says-cm/2919599/'],
 'samr':['Kasara tunnels: Free Press Journal, June 2025','https://www.freepressjournal.in/mumbai/maharashtra-news-final-76km-stretch-of-samruddhi-mahamarg-linking-igatpuri-to-thane-set-for-inauguration-mumbai-nagpur-travel-time-to-halve'],
 'muku':['Mukundra tunnel: ThePrint, August 2026','https://theprint.in/india/indias-first-eight-lane-tunnel-in-kota-hit-by-waterlogging-seepage-official-flags-shortcomings/3012790/'],
 'coas':['Mumbai coastal road tunnels: Construction World','https://www.constructionworld.in/transport-infrastructure/highways-and-roads-infrastructure/-india---s-first-undersea-road-tunnel---mumbai-coastal-road/31627'],
 'zoji':['Zoji-la Tunnel: Wikipedia, December 2026','https://en.wikipedia.org/wiki/Zoji-la_Tunnel'],
 'silk':['Silkyara tunnel: ETV Bharat, February 2026','https://www.etvbharat.com/en/bharat/silkyara-tunnel-in-uttarkashi-where-41-workers-were-trapped-after-2023-landslide-to-open-early-2027-enn26020904299'],
 'shin':['Shinku La: Wikipedia, December 2026','https://en.wikipedia.org/wiki/Shinku_La'],
 'than':['Thane–Borivali Twin Tunnel: Wikipedia, December 2026','https://en.wikipedia.org/wiki/Thane%E2%80%93Borivali_Twin_Tunnel'],
 'gmlr':['Goregaon–Mulund tunnels: Free Press Journal, 2026','https://www.freepressjournal.in/mumbai/mumbais-gmlr-project-advances-as-2nd-tbm-joins-excavation-of-twin-tunnels'],
 'oran':['Orange Gate tunnel: Free Press Journal, 2026','https://www.freepressjournal.in/mumbai/mumbais-underground-tunnel-from-orange-gate-to-marine-drive-14-complete'],
 'waya':['Wayanad Tunnel: Wikipedia, December 2026','https://en.wikipedia.org/wiki/Wayanad_Tunnel'],
 'brah':['Brahmaputra tunnel: ETV Bharat, February 2026','https://www.etvbharat.com/en/bharat/cabinet-approves-construction-of-road-cum-rail-tunnel-under-brahmaputra-river-enn26021404334'],
 'beng':['Bengaluru tunnel road: The News Minute, 2026','https://www.thenewsminute.com/karnataka/hebbal-silk-board-tunnel-alignment-will-skip-lalbagh-says-min-krishna-byre-gowda'],
 'sikk':['Sivok–Rangpo tunnels: Daily Pioneer, November 2026','https://dailypioneer.com/states/longest-tunnel-on-sikkims-sivok-rangpo-rail-line-completed-line-not-yet-operational'],
 'aqua':['Aqua Line, Mumbai Metro: Wikipedia','https://en.wikipedia.org/wiki/Aqua_Line_(Mumbai_Metro)'],
 'slbc':['SLBC tunnel: The South First, December 2026','https://thesouthfirst.com/telangana/more-than-a-year-later-construction-of-slbc-tunnel-inching-towards-2028-deadline/'],
 'veli':['Veligonda Project: All India Radio News, August 2026','https://newsonair.gov.in/andhra-pradesh-cm-n-chandrababu-naidu-inaugurates-first-phase-of-veligonda-project/'],
 'parb':['Parbati II: NHPC','https://www.nhpcindia.com/welcome/project_detail/2/index.php'],
 'nath':['Nathpa Jhakri Dam: Wikipedia','https://en.wikipedia.org/wiki/Nathpa_Jhakri_Dam'],
 'kish':['Kishanganga project: Wikipedia','https://en.wikipedia.org/wiki/Kishanganga_Hydroelectric_Project'],
 'paka':['Pakal Dul Dam: Wikipedia','https://en.wikipedia.org/wiki/Pakal_Dul_Dam']}
T=[
('Atal Tunnel',0,77.1483,32.4013,9.02,0,2020,1,'Under the Rohtang Pass, on the road from Manali to Lahaul. It keeps the valley open through the winter','atal'),
('Dr Syama Prasad Mookerjee Tunnel',0,75.2793,33.0463,9.28,0,2017,1,'Between Chenani and Nashri on the Jammu to Srinagar road. It cuts 41 km from the journey','chen'),
('Banihal–Qazigund road tunnel',0,75.1729,33.4895,8.45,0,2021,1,'Two tubes on the Jammu to Srinagar road, 16 km shorter than the way over the pass','bani'),
('Sonamarg Tunnel',0,75.1833,34.3067,6.4,0,2025,1,'On the Srinagar to Leh road. Sonamarg can now be reached all year','pib'),
('Sela Tunnel',0,92.0827,27.5073,1.56,0,2024,1,'The longer of two tunnels under the Sela Pass, on the road to Tawang','sela'),
('Jawahar Tunnel',0,75.209,33.508,2.85,0,1956,1,'The first road tunnel through the Pir Panjal hills, for years the only winter road into Kashmir','jawa'),
('Kuthiran Tunnel',0,76.381,10.5715,.96,0,2022,1,'Two tubes on the Thrissur to Palakkad road. The first opened in July 2021','kuth'),
('Lonavala tunnel, Mumbai–Pune Expressway',0,73.375,18.752,8.92,0,2026,1,'The longer of two tunnels on the new 13.3 km link. Open to cars and buses since 1 May 2026','miss'),
('Kasara tunnel, Samruddhi Expressway',0,73.52,19.665,7.78,0,2025,1,'Two tubes of 17.5 m width between Igatpuri and Vashala, past the Kasara Ghat','samr'),
('Mukundra tunnel, Delhi–Mumbai Expressway',0,75.985,24.815,4.9,0,2026,1,'Under the Mukundra Hills tiger reserve. Open on trial since 27 July 2026','muku'),
('Mumbai coastal road tunnel',0,72.802,18.956,2.07,0,2024,1,'Two tubes under Malabar Hill and the edge of the sea, from Girgaon to Priyadarshini Park','coas'),
('Zoji La tunnel',0,75.4719,34.2789,13.15,1,2028,1,'On the Srinagar to Leh road. It was dug through on 9 June 2026 and is due to open in February 2028','zoji'),
('Silkyara–Barkot tunnel',0,78.266,30.757,4.53,1,2027,1,'On the road to Yamunotri. 41 workers were trapped here for 17 days in 2023. It was dug through in April 2025 and should open early in 2027','silk'),
('Shinku La tunnel',0,77.2,32.905,4.1,1,2028,.5,'Between Lahaul and Zanskar, on a third road to Leh. Half of it had been dug by May 2026','shin'),
('Thane–Borivali tunnel',0,72.915,19.232,10.25,1,None,None,'Two tubes under the Sanjay Gandhi National Park in Mumbai','than'),
('Goregaon–Mulund tunnel',0,72.905,19.172,4.7,1,2028,.04,'Two tubes under the Sanjay Gandhi National Park. Two machines are digging','gmlr'),
('Orange Gate–Marine Drive tunnel',0,72.834,18.95,6.52,1,None,.14,'Under south Mumbai, up to 50 m deep. Digging began in January 2026','oran'),
('Kozhikode–Wayanad tunnel',0,76.095,11.475,8.1,1,2029,None,'Between Anakkampoyil and Kalladi. Work was launched on 31 August 2025 and blasting began in March 2026','waya'),
('Brahmaputra tunnel, Gohpur–Numaligarh',0,93.68,26.79,15.79,2,None,0,'For road and rail under the river. The Union Cabinet approved it on 14 February 2026','brah'),
('Hebbal–Silk Board tunnel road',0,77.592,12.975,16.7,2,None,0,'Under Bengaluru. The contract had not been given by late September 2026','beng'),
('Mumbai–Ahmedabad bullet train tunnel',1,72.955,19.115,21,1,2028,None,'From Bandra Kurla Complex to Shilphata, 7 km of it under Thane Creek. A first 4.8 km stretch has been dug through','pib'),
('Devprayag–Janasu tunnel',1,78.655,30.195,14.8,1,2027,1,'On the Rishikesh to Karnaprayag line. It has been dug through; the line is not open yet','pib'),
('Saheibung tunnel (T-12)',1,93.7321,24.8547,10.28,1,None,None,'On the line from Jiribam to Imphal','rail'),
('Vizhinjam port tunnel',1,77.02,8.402,9.02,1,2028,None,'It will link Vizhinjam port to the railway at Balaramapuram','rail'),
('Sivok–Rangpo tunnel T-10',1,88.4294,27.0628,5.3,1,2027,1,'The longest on the line to Sikkim. It was dug through on 27 November 2026, the last of 14 tunnels','sikk'),
('Aqua Line, Mumbai Metro',2,72.848,19.04,33.5,0,2025,1,'Almost the whole line runs underground, with 26 stations below the streets. The last part opened in October 2025','aqua'),
('Hooghly metro tunnel, Kolkata',2,88.3425,22.579,.52,0,2024,1,'The part under the river between Howrah and Kolkata, the first metro tunnel under a river in India','pib'),
('Srisailam Left Bank Canal tunnel',3,78.87,16.33,43.93,1,2028,.8,'To carry Krishna water to Nalgonda. Eight workers died when it caved in on 22 February 2025. Work began again a year later; 8.75 km was left in December 2026','slbc'),
('Parbati II water tunnel',3,77.33,31.79,31.52,0,2025,1,'It takes the Parbati to an 800 MW power station. The longest tunnel of a power station in India','parb'),
('Nathpa Jhakri water tunnel',3,77.84,31.53,27.4,0,2004,1,'It takes the Sutlej to a 1,500 MW power station','nath'),
('Kishanganga water tunnel',3,74.70,34.56,23.2,0,2018,1,'It takes the Kishanganga under the hills to a power station near Bandipora','kish'),
('Veligonda tunnels',3,79.03,15.93,18.8,0,2026,1,'Two tunnels under the Nallamala hills. They have carried Krishna water since 31 August 2026','veli'),
('Pakal Dul water tunnel',3,75.80,33.41,10,1,2027,None,'It will take the Marusudar to a 1,000 MW power station on the Chenab','paka'),
]
# rail tunnels in use, 2 km and more, from the list; places without coordinates are set by the stations on either side
RAIL='''T-50, Khari–Sumber|75.1204|33.3037|12.775|2024|The longest rail tunnel in use in India, on the line to Kashmir
Pir Panjal tunnel|75.194|33.4623|11.215|2013|Between Banihal and Qazigund, on the line to Kashmir
T-44, Sawalkote–Sangaldan|75.0287|33.212|11.13|2025|
T-49, Sangaldan–Sumber|75.0267|33.2863|10.178|2024|
T-42, Dugga–Sawalkote|74.9408|33.177|9.316|2025|
T-52, Khari–Banihal|75.138|33.3909|8.61|2024|
Rapuru tunnel|79.4761|14.1375|6.642|2019|Between Vellikallu and Cherlopalli, on the Obulavaripalle to Krishnapatnam line
Karbude tunnel|73.4164|17.1025|6.506|1997|The longest on the Konkan Railway
T-43, Sawalkote–Sangaldan|75.0421|33.1698|6.292|2025|
T-36, Reasi–Bakkal|74.8753|33.0926|5.941|2025|
T-34, Katra–Reasi|74.9157|33.0345|5.098|2025|
Nathuwadi tunnel|73.3872|17.8936|4.389|1997|On the Konkan Railway
Tike tunnel|73.395|16.98|4.077|1997|On the Konkan Railway
Berdewadi tunnel|73.6061|16.8953|4|1997|On the Konkan Railway
T-37, Bakkal–Dugga|74.874|33.1576|3.493|2025|
Savarde tunnel|73.5219|17.4597|3.429|1997|On the Konkan Railway
Barcem tunnel|74.0317|15.0636|3.343|1997|On the Konkan Railway
Borail tunnel|93.02|25.13|3.235|2015|Between Jatinga Lampur and New Haflong
T-33, Katra–Reasi|74.9174|33.0057|3.209|2025|
T-23, Udhampur–Chak Rakhwal|75.1589|32.9414|3.12|2014|
T-35, Katra–Reasi|74.9106|33.0835|3.007|2025|
Karwar tunnel|74.18|14.765|2.95|1997|On the Konkan Railway
Ankola tunnel (T-84)|74.265|14.70|2.83|1997|On the Konkan Railway
Chowk tunnel|73.2861|18.9181|2.628|2006|Between Panvel and Karjat
Parchuri tunnel|73.4825|17.1583|2.552|1997|On the Konkan Railway
Lalsot tunnel|76.33|26.62|2.51|2014|Between Didwana and Indawa
Khowai tunnel|91.68|23.87|2.5|2008|Between Mungiakami and Shambuhari
T-25, Chak Rakhwal–Katra|75.052|32.9458|2.497|2014|
Sangar tunnel|75.03|32.82|2.454|2005|Between Sangar and Manwal
Monkey Hill tunnel|73.37|18.79|2.304|1982|On the Bhor Ghat, between Karjat and Khandala
Mohape tunnel|73.14|18.945|2.304|1997|Between Mohape and Panvel
Aravali tunnel|73.50|17.30|2.161|1997|On the Konkan Railway
Chiplun tunnel|73.525|17.505|2.116|1997|On the Konkan Railway
Tamenglong tunnel (T-8)|93.23|24.80|2.052|2016|On the line from Jiribam to Imphal
Parsik tunnel|73.0152|19.1887|1.681|1916|On the old main line between Thane and Mumbra'''
for r in RAIL.split('\n'):
    n,x,y,k,a,t=r.split('|')
    T.append((n,1,float(x),float(y),float(k),0,int(a),1,t or ('On the line to Kashmir' if n.startswith('T-') else ''),'rail'))
