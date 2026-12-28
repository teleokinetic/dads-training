// The first program, kept for the tests so they don’t change every time his program does.
// The program. Edit here, ship, done: only his logs live on his phone,
// so changing this file never touches what he has recorded.
//   id    keep it stable, his history hangs on it
//   sets  how many buttons he gets      reps  the starting number
//   unit  'reps' | 'sec' | 'steps'      side  true = each side
//   load  true = has a weight           step  how much + and - change it
//   clip  file name in clips/ (clip.mp4 + clip.webp). Drop in a filmed one any time.
// Upper body: add moves to day a and day b, clip is optional.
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
    a: { name: 'Squat & Bridge', sub: 'Day A', moves: [
      { id: 'box-squat', name: 'Goblet squat to a box', sets: 2, reps: 8, load: true, step: 5, clip: 'box',
        cue: 'Three seconds down, touch the box, stand up. You should have about four more in you.' },
      { id: 'bridge', name: 'Bridge', sets: 2, reps: 10, clip: 'bridge',
        cue: 'Hold 5 seconds at the top. Feel it in your seat, not your back.' },
      { id: 'standing-turn', name: 'Standing hip turn', sets: 2, reps: 5, side: true, clip: 'pivot',
        cue: 'One foot stays planted. Slowly turn your hips toward that leg, only as far as feels easy.' },
    ] },
    b: { name: 'Hinge & Split Squat', sub: 'Day B', moves: [
      { id: 'block-deadlift', name: 'Dumbbell deadlift from blocks', sets: 2, reps: 8, load: true, step: 5, clip: 'hinge',
        cue: 'Start with the weights at knee height. Hips go back, long spine, stand tall.' },
      { id: 'split-squat', name: 'Split squat, hand on a rail', sets: 2, reps: 6, side: true, clip: 'split',
        cue: 'Most of your weight on the front foot. Only as deep as feels good.' },
      { id: 'carry', name: 'One-hand carry', sets: 2, reps: 30, unit: 'steps', side: true, load: true, step: 5, clip: 'carry',
        cue: 'Walk tall and don’t lean. Then switch hands.' },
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
