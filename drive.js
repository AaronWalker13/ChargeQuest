// Coordinates are in the road illustration's native 1774 × 887 space.
(() => {
  const canvas = document.querySelector('.scene canvas');
  const ctx = canvas.getContext('2d');
  const button = document.getElementById('motion');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  // Time, rear axle x, road contact y, perspective scale, signed turn.
  const route = [
    [0, 1200, 1110, 2.9, -.14],
    [1, 1187, 866, 2.05, -.14],
    [2, 1178, 798, 1.55, .06],
    [3, 1201, 751, 1.19, .61],
    [4, 1260, 718, .89, .86],
    [5, 1311, 693, .67, .58],
    [5.9, 1326, 674, .53, -.12],
    [6.8, 1305, 655, .42, -.84],
    [8, 1260, 637, .33, -.8],
    [8.7, 1248, 627, .27, -.1],
    [9.5, 1259, 618, .21, .8],
    [11, 1302, 609, .13, 1],
    [12, 1335, 605, .08, 1]
  ];

  // Cubic interpolation avoids abrupt heading changes at the bends.
  function sample(t) {
    const i = route.findIndex(row => row[0] > t) - 1;
    const a = route[Math.max(0,i-1)], b = route[i], c = route[i+1];
    const d = route[Math.min(route.length-1,i+2)];
    const u = (t-b[0])/(c[0]-b[0]);
    return [1,2,3,4].map(k => b[k] + .5*u*((c[k]-a[k]) +
      u*((2*a[k]-5*b[k]+4*c[k]-d[k])+u*(3*(b[k]-c[k])+d[k]-a[k]))));
  }

  function shape(color, path) {
    ctx.fillStyle = color;
    ctx.fill(new Path2D(path));
  }

  function wheel(x,y,width,height) {
    ctx.fillStyle = '#10251e';
    ctx.beginPath();
    ctx.ellipse(x,y,width,height,0,0,Math.PI*2);
    ctx.fill();
  }

  function draw(t) {
    const [x,y,scale,turn] = sample(t);
    const side = Math.abs(turn);
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.save();
    ctx.translate(x,y);
    ctx.scale(turn < 0 ? -scale : scale, scale);
    ctx.globalAlpha = Math.min(1,(12-t)*1.8);
    ctx.fillStyle = '#071f18a8';
    ctx.beginPath();
    ctx.ellipse(-6,-6,65+side*28,10,-.04,0,2*Math.PI);
    ctx.fill();

    // The far axle and passenger cabin rotate into view independently.
    const nose = 42 + 60*side;
    const rim = 51 - 9*side;
    wheel(nose-8,-26,9,15);
    shape('#b6bba9', `M0 -75 L${nose-26} -77 Q${nose-20} -77 ${nose-6} -56
      L${nose+5} -48 Q${nose+10} -38 ${nose+6} -21 L${nose+1} -20
      Q${nose-6} -52 ${nose-17} -19 L32 -9Z`);
    shape('#173c34', `M28 -73 L${nose-27} -73 L${nose-9} -54 L35 -49Z`);
    shape('#f9f4dc', `M-33 -75 Q7 -86 ${nose-26} -77 L37 -68Z`);
    shape('#d8d7c3', `M${rim} -45 L${nose+4} -50 L${nose+4} -46 L${rim} -39Z`);
    wheel(-rim+8,-16,10,16);
    wheel(rim-5,-16,10,16);
    ctx.scale(rim/51,1);
    shape('#faf4df','M-54 -22 L-54 -47 Q-53 -51 -48 -53 L-41 -72 Q-39 -79 -30 -79 H30 Q39 -79 41 -72 L48 -53 Q54 -50 54 -44 V-22 L47 -12 H-47Z');
    shape('#102e28','M-44 -55 L-37 -72 Q0 -77 37 -72 L44 -55 Q0 -51 -44 -55Z');
    shape('#315348','M-37 -72 L-3 -74 L-19 -55 L-43 -56Z');
    shape('#d6d2ba','M-53 -38 Q0 -30 53 -38 L51 -20 H-51Z');
    shape('#203a31','M-54 -23 Q0 -17 54 -23 L50 -11 H-50Z');
    shape('#941f18','M-53 -49 H53 L49 -41 H32 L28 -46 H-28 L-32 -41 H-49Z');
    shape('#ff6042','M-51 -48 H-30 L-34 -44 H-49Z M51 -48 H30 L34 -44 H49Z');
    shape('#fff9df','M-11 -35H11V-28H-11Z');
    ctx.restore();
  }

  let elapsed = 3450;
  let lastTime;
  let frame;
  let playing = !reduced.matches;
  function tick(now) {
    if (lastTime !== undefined) elapsed = (elapsed + Math.min(now-lastTime,100)) % 12000;
    lastTime = now;
    draw(elapsed/1000);
    frame = requestAnimationFrame(tick);
  }
  function sync() {
    cancelAnimationFrame(frame);
    lastTime = undefined;
    button.setAttribute('aria-label', playing ? 'Pause drive' : 'Play drive');
    button.title = button.getAttribute('aria-label');
    button.querySelector('path').setAttribute('d', playing ? 'M8 5v14M16 5v14' : 'M7 5l11 7-11 7z');
    if (playing && !document.hidden) frame = requestAnimationFrame(tick);
    else draw(elapsed/1000);
  }
  button.onclick = () => { playing = !playing; sync(); };
  reduced.addEventListener('change', () => { playing = !reduced.matches; sync(); });
  document.addEventListener('visibilitychange', sync);
  sync();
})();
