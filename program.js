// The program. Edit here, ship, done: only his logs live on his phone,
// so changing this file never touches what he has recorded.
//   id    keep it stable, his history hangs on it
//   sets  how many buttons he gets      reps  the starting number
//   unit  'reps' | 'sec' | 'steps' | 'min'      side  true = each side
//   load  true = has a weight           step  how much + and - change it
//   clip  file name in clips/ (clip.mp4 + clip.webp). Drop in a filmed one any time.
//   part  a small heading above this move (optional)
// The same id on both days is one lift: its weight carries over and it shows once in Progress.
// weekday (0 Sunday to 6 Saturday) is when a gym day is planned: home offers whichever comes next.
// The cardio page is the day called cardio: one button per machine or walk, reps is the minutes it starts at.
const PROGRAM = {
  who: 'Dad',
  gymGoal: 2, homeGoal: 4,
  days: {
    home: { name: 'Home routine', sub: '10 minutes, most days', moves: [
      { id: 'hip-turn', name: 'Slow hip turns', sets: 2, reps: 5, side: true, clip: 'turn',
        cue: 'Left side first. Help the thigh roll in with a hand, stop before it hurts, then let go and hold it there for 5 seconds.' },
      { id: 'rock-back', name: 'Hands and knees, rock back', sets: 1, reps: 8, clip: 'rock',
        cue: 'Flat back. Sit your hips toward your heels and stop where your back wants to round. One breath there.' },
      { id: 'counter-fold', name: 'Counter fold', sets: 1, reps: 8, clip: 'fold',
        cue: 'Soft knees. Push your hips behind you until you feel the backs of your legs.' },
      { id: 'balance', name: 'One-leg balance', sets: 3, reps: 20, unit: 'sec', side: true, clip: 'bal',
        cue: 'Fingertips on the counter. When 30 seconds is easy, turn your head side to side.' },
    ] },
    a: { name: 'Tuesday strength', sub: 'Full body', weekday: 2, moves: [
      { id: 'box-squat', part: 'Legs', name: 'Goblet squat to a box', sets: 2, reps: 8, load: true, step: 5, clip: 'box',
        cue: 'Three seconds down, touch the box, stand up. You should have about four more in you.' },
      { id: 'kickback', name: 'Kickback machine', sets: 2, reps: 10, side: true, load: true, step: 5, clip: 'machine',
        cue: 'Chest on the pad. Push back until your thigh lines up with your body, pause, come back slow. Your low back stays still.' },
      { id: 'calf-reach', name: 'Calf raise with overhead reach', sets: 2, reps: 8, side: true, clip: 'calf',
        cue: 'Stand on one leg, other knee up. Reach tall with the arm on the lifted-knee side, fingertips of the other hand on a rail. Up tall, down slow.' },
      { id: 'pulldown', part: 'Upper body', name: 'Lat pulldown', sets: 2, reps: 10, load: true, step: 10, clip: 'pulldown',
        cue: 'Pull the bar to your upper chest, elbows down. Let it up slowly.' },
      { id: 'low-row', name: 'Low row', sets: 2, reps: 10, load: true, step: 10, clip: 'lowrow',
        cue: 'Stay tall. Elbows go straight back, squeeze, then reach forward slowly.' },
      { id: 'incline-press', name: 'Incline press', sets: 2, reps: 10, load: true, step: 5, clip: 'incline',
        cue: 'Press up over your chest. Take two or three seconds to come down.' },
      { id: 'crunch', name: 'Ab crunch', sets: 2, reps: 10, load: true, step: 5, clip: 'crunch',
        cue: 'Light and slow. Curl your ribs toward your hips and breathe out. Stop before your back complains.' },
      { id: 'pushdown', part: 'Arms', name: 'Triceps press-down', sets: 2, reps: 10, load: true, step: 5, clip: 'pushdown',
        cue: 'Elbows close to your sides. Press the handles down until your arms are straight, come up slowly.' },
      { id: 'curl', name: 'Biceps curl', sets: 2, reps: 10, load: true, step: 5, clip: 'curl',
        cue: 'Arms stay on the pad. Curl up, lower slowly.' },
    ] },
    b: { name: 'Thursday strength', sub: 'Full body', weekday: 4, moves: [
      { id: 'pull-through', part: 'Legs', name: 'Cable pull-through', sets: 2, reps: 10, load: true, step: 5, clip: 'pull',
        cue: 'Hips go back, long spine, hands reach between your thighs. Stand tall and squeeze. Don’t lean back.' },
      { id: 'step-up', name: 'Step-up', sets: 2, reps: 8, side: true, clip: 'step',
        cue: 'Hand near a rail. Push through the foot on the step. Slow on the way down.' },
      { id: 'pulldown', part: 'Upper body', name: 'Lat pulldown', sets: 2, reps: 10, load: true, step: 10, clip: 'pulldown',
        cue: 'Pull the bar to your upper chest, elbows down. Let it up slowly.' },
      { id: 'high-row', name: 'High row', sets: 2, reps: 10, load: true, step: 10, clip: 'highrow',
        cue: 'Chest on the pad. Pull your elbows down and back, squeeze, then reach up slowly.' },
      { id: 'machine-press', name: 'Machine press', sets: 2, reps: 10, load: true, step: 10, clip: 'press',
        cue: 'Back on the pad. Press forward, then take two or three seconds to come back.' },
      { id: 'pushdown', part: 'Arms', name: 'Triceps press-down', sets: 2, reps: 10, load: true, step: 5, clip: 'pushdown',
        cue: 'Elbows close to your sides. Press the handles down until your arms are straight, come up slowly.' },
      { id: 'curl', name: 'Biceps curl', sets: 2, reps: 10, load: true, step: 5, clip: 'curl',
        cue: 'Arms stay on the pad. Curl up, lower slowly.' },
      { id: 'carry', part: 'Last one', name: 'One-hand carry', sets: 2, reps: 30, unit: 'steps', side: true, load: true, step: 5, clip: 'carry',
        cue: 'Walk tall and don’t lean. Then switch hands.' },
    ] },
    cardio: { name: 'Cardio', sub: 'Add your minutes', moves: [
      { id: 'walk', name: 'Outdoor walk', sets: 1, reps: 20, unit: 'min', clip: 'dogs',
        cue: 'With or without the dogs. Walk tall, easy pace, and switch leash hands now and then.' },
      { id: 'treadmill', name: 'Treadmill', sets: 1, reps: 20, unit: 'min', clip: 'tread',
        cue: 'Walk tall and let your arms swing. Use the rail to get on and off.' },
      { id: 'stairmaster', name: 'Stairmaster', sets: 1, reps: 10, unit: 'min', clip: 'climb',
        cue: 'Whole foot on each step. Light hands on the rails, no leaning on your arms.' },
      { id: 'bike', name: 'Stationary bike', sets: 1, reps: 20, unit: 'min', clip: 'bike',
        cue: 'Set the seat so your knee keeps a small bend at the bottom.' },
      { id: 'elliptical', name: 'Elliptical', sets: 1, reps: 20, unit: 'min', clip: 'ellip',
        cue: 'Stand tall with your feet flat. Push and pull with your arms.' },
    ] },
  },
  // Each goal is four steps. He taps the one he's on.
  goals: [
    { id: 'walk', name: 'Walking and turning', steps: ['I notice it', 'Sometimes', 'Rarely', 'Never think about it'] },
    { id: 'reach', name: 'How far I can reach down', steps: ['Knees', 'Below the knees', 'Mid-shin', 'Ankles'] },
    { id: 'balance', name: 'Balance on my left leg', steps: ['10 seconds', '20 seconds', '30 seconds', '30, turning my head'] },
    { id: 'squat', name: 'How low I can sit with control', steps: ['High box', 'Bench', 'Chair', 'Chair, with a weight'] },
  ],
};
