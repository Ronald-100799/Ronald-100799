# Manual span decisions (from per-second strips + pose/motion summaries). Crops are automatic unless given.
import json, os, re
P = [
 ("Incline Dumbbell Press","Chest",[("0001",[[2.0,36]]),("0002",[[39,54.5]])]),
 ("Flat Dumbbell Press","Chest",[("0003",[[1.5,27.6],[30.0,53.5]])]),
 ("Smith Machine Incline Press","Chest",[("0005",[[0,26]]),("0014",[[74,104.6]])]),
 ("Barbell Bench Press","Chest",[("0007",[[0,20],[28,36.6]])]),
 ("Push-Ups","Chest",[("0008",[[1.0,17.0]]),("0009",[[12.0,27.0]])]),
 ("Seated Cable Fly","Chest",[("0010",[[16,50],[86,108.5]])]),
 ("Pec Deck Fly","Chest",[("0011",[[0,30],[64,87]])]),
 ("Cable Crossover","Chest",[("0016",[[0,24],[44,52]])]),
 ("Seated Machine Chest Press","Chest",[("0038",[[25,50],[68,83]])]),
 ("Kneeling Single-Arm Cable Row","Back",[("0012",[[0.5,24]]),("0013",[[24,40]])]),
 ("Lat Pulldown","Back",[("0018",[[1.5,28],[58,79.5]])]),
 ("Seated Cable Row","Back",[("0019",[[0,22],[57,76]])]),
 ("Lat Pulldown (Variation 2)","Back",[("0020",[[0.5,22]]),("0021",[[22,39.5]])]),
 ("Assisted Pull-Up","Back",[("0022",[[2,26],[50,64.5]])]),
 ("Straight-Arm Cable Pulldown","Back",[("0023",[[0,20],[36,47.5]])]),
 ("Single-Arm Dumbbell Row","Back",[("0025",[[4,30]]),("0026",[[13,25.9]])]),
 ("Barbell Bent-Over Row","Back",[("0027",[[0,12.9]])]),
 ("Chest-Supported T-Bar Row","Back",[("0029",[[3,20],[35,43.5]])]),
 ("Incline Bench Dumbbell Row","Back",[("0031",[[0,18],[24,32.5]])]),
 ("Dumbbell Romanian Deadlift (Version 2)","Hamstrings",[("0032",[[0,22],[33,45.5]])]),
 ("Back Extension","Back",[("0033",[[17.3,30],[34,42]])]),
 ("Machine Pulldown","Back",[("0039",[[0,18],[26,34]])]),
 ("Cable Lateral Raise","Shoulders",[("0017",[[0,18],[32,40.5]])]),
 ("Seated Dumbbell Shoulder Press","Shoulders",[("0035",[[0,21]]),("0036",[[31,51.9]])]),
 ("Machine Shoulder Press","Shoulders",[("0037",[[0,24],[56,72]])]),
 ("Dumbbell Lateral Raise","Shoulders",[("0040",[[0,7.5],[19,32.5]])]),
 ("Seated Dumbbell Curl","Biceps",[("0034",[[0,34.9]])]),
 ("Reclined Leg Machine","Quads",[("0041",[[18,40]]),("0042",[[62,87]])]),
 ("Smith Machine Squat","Quads",[("0043",[[3,30],[95,110.5]])]),
 ("Leg Extension","Quads",[("0044",[[10,32],[40,48.5]])]),
 ("Dumbbell Split Squat","Quads",[("0049",[[16,34]]),("0052",[[26,43]])]),
 ("Leg Press","Quads",[("0056",[[0,20],[36,46.9]])]),
 ("Walking Lunges","Quads",[("0057",[[5,25],[45,61]])]),
 ("Walking Lunges (Side View)","Quads",[("0058",[[1,19]])]),
 ("Seated Leg Curl","Hamstrings",[("0045",[[16.5,38],[50,63]])]),
 ("Lying Leg Curl","Hamstrings",[("0046",[[3,20],[29,39.5]])]),
 ("Dumbbell Romanian Deadlift","Hamstrings",[("0051",[[10,30],[42,54.5]])]),
 ("Barbell Romanian Deadlift","Hamstrings",[("0059",[[1,18],[78,91]])]),
 ("45-Degree Hip Extension","Glutes",[("0047",[[4,24],[36,46.5]])]),
 ("Glute Kickback Machine","Glutes",[("0048",[[27,48],[58,70]])]),
 ("Barbell Hip Thrust","Glutes",[("0050",[[0,24],[66,83.5]])]),
 ("Smith Machine Calf Raise","Calves",[("0055",[[1,20]]),("0054",[[36,50.5]])]),
]
keep = {'smith_flat_bench_press.json','chest_supported_cable_row.json'}
for f in os.listdir('plans'):
    if f not in keep: os.remove('plans/'+f)
for name, g, clips in P:
    slug = re.sub(r'[^a-z0-9]+','_',name.lower()).strip('_')
    json.dump({"name":name,"group":g,"clips":[{"n":n,"spans":s} for n,s in clips]}, open(f'plans/{slug}.json','w'))
print(len(os.listdir('plans')))
