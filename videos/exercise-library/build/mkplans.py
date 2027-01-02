# Manual span decisions (from per-second strips + pose/motion summaries). Crops are automatic unless given.
import json, os, re
P = [
 ("Incline Dumbbell Press","Chest",[("0001",[[9.5,34]]),("0002",[[39,54.0]])]),
 ("Flat Dumbbell Press","Chest",[("0003",[[8.5,27.6],[30.0,52.5]])]),
 ("Smith Machine Incline Press","Chest",[("0005",[[0.5,26]]),("0014",[[86,104.7]])]),
 ("Barbell Bench Press","Chest",[("0007",[[1.0,20],[28,35.5]])]),
 ("Push-Ups","Chest",[("0008",[[1.5,17.0]]),("0009",[[12.0,25.0]])]),
 ("Seated Cable Fly","Chest",[("0010",[[23.5,50],[92,107.5]])]),
 ("Pec Deck Fly","Chest",[("0011",[[0,28],[68,86.5]])]),
 ("Cable Crossover","Chest",[("0016",[[0,22],[40,51]])]),
 ("Seated Machine Chest Press","Chest",[("0038",[[27,50],[68,81.8]])]),
 ("Smith Machine Flat Bench Press","Chest",[("0004",[[0.5,26.0,[0.55,0.6,0.84]],[44.0,55.8,[0.55,0.6,0.84]]])]),
 ("Kneeling Single-Arm Cable Row","Back",[("0012",[[1.5,24]]),("0013",[[24,39.3]])]),
 ("Lat Pulldown","Back",[("0018",[[10,30],[60,78.5]])]),
 ("Seated Cable Row","Back",[("0019",[[0,22],[60,74.8]])]),
 ("Lat Pulldown (Variation 2)","Back",[("0020",[[0.5,22]]),("0021",[[22,37.5]])]),
 ("Assisted Pull-Up","Back",[("0022",[[5,26],[48,62.0]])]),
 ("Straight-Arm Cable Pulldown","Back",[("0023",[[0,20],[36,47.2]])]),
 ("Chest-Supported Cable Row","Back",[("0024",[[3.0,30.4,[0.42,0.6,0.66]],[35.0,50.0,[0.47,0.6,0.78]]])]),
 ("Single-Arm Dumbbell Row","Back",[("0025",[[13.5,32]]),("0026",[[13,24.2]])]),
 ("Barbell Bent-Over Row","Back",[("0027",[[0,12.9]])]),
 ("Chest-Supported T-Bar Row","Back",[("0029",[[3.5,20],[33,43.0]])]),
 ("Incline Bench Dumbbell Row","Back",[("0031",[[0,16],[22,30.5]])]),
 ("Back Extension","Back",[("0033",[[37,52],[56,68.5]])]),
 ("Machine Pulldown","Back",[("0039",[[0,16],[25,33.6]])]),
 ("Cable Lateral Raise","Shoulders",[("0017",[[3.5,20],[31,39.8]])]),
 ("Seated Dumbbell Shoulder Press","Shoulders",[("0035",[[1.0,21]]),("0036",[[31,45.8]])]),
 ("Machine Shoulder Press","Shoulders",[("0037",[[0,24],[58,72.5]])]),
 ("Dumbbell Lateral Raise","Shoulders",[("0040",[[0,7.5],[19,31.3]])]),
 ("Seated Dumbbell Curl","Biceps",[("0034",[[0,34.9]])]),
 ("Reclined Leg Machine","Quads",[("0041",[[21,42]]),("0042",[[66,87.2]])]),
 ("Smith Machine Squat","Quads",[("0043",[[3,28],[92,108.5]])]),
 ("Leg Extension","Quads",[("0044",[[16,34],[40,48.5]])]),
 ("Bulgarian Split Squat","Quads",[("0049",[[31,52],[121,136.0]])]),
 ("Standing Lunges","Quads",[("0052",[[5,22],[30,39.8]])]),
 ("Leg Press","Quads",[("0056",[[0,20],[34,45.9]])]),
 ("Walking Lunges","Quads",[("0057",[[9,27],[45,57.8]])]),
 ("Walking Lunges (Side View)","Quads",[("0058",[[4.5,17.5]])]),
 ("Seated Leg Curl","Hamstrings",[("0045",[[19.5,40],[50,63.3]])]),
 ("Lying Leg Curl","Hamstrings",[("0046",[[10.5,24],[30,38.0]])]),
 ("Dumbbell Romanian Deadlift","Hamstrings",[("0051",[[11.5,30],[42,53.6]])]),
 ("Dumbbell Romanian Deadlift (Version 2)","Hamstrings",[("0032",[[5,22],[33,43.8]])]),
 ("Barbell Romanian Deadlift","Hamstrings",[("0059",[[58.5,74],[80,88.5]])]),
 ("45-Degree Hip Extension","Glutes",[("0047",[[5.5,24],[36,45.0]])]),
 ("Glute Kickback Machine","Glutes",[("0048",[[30,48],[58,70]])]),
 ("Barbell Hip Thrust","Glutes",[("0050",[[6.5,26],[66,78.5]])]),
 ("Smith Machine Calf Raise","Calves",[("0055",[[2.3,20]]),("0054",[[36,49.3]])]),
]
keep = set()
for f in os.listdir('plans'):
    if f not in keep: os.remove('plans/'+f)
for name, g, clips in P:
    slug = re.sub(r'[^a-z0-9]+','_',name.lower()).strip('_')
    json.dump({"name":name,"group":g,"clips":[{"n":n,"spans":s} for n,s in clips]}, open(f'plans/{slug}.json','w'))
print(len(os.listdir('plans')))
