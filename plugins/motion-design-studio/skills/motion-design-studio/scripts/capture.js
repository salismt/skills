// Average shutter samples in linear light. Read each canvas before the browser
// can discard a WebGL drawing buffer. The film itself stays editable.
() => {
  const film = document.querySelector('canvas#film');
  const {width:w, height:h} = film;
  const frame = document.createElement('canvas');
  frame.width = w;
  frame.height = h;
  const ctx = frame.getContext('2d', {alpha:false, willReadFrequently:true});
  const sum = new Float32Array(w*h*4);
  const lin = Float32Array.from({length:256}, (_,i) => {
    const y = i/255;
    return y <= .04045 ? y/12.92 : ((y+.055)/1.055)**2.4;
  });
  const srgb = Uint8ClampedArray.from({length:65536}, (_,i) => {
    const y = i/65535;
    return 255*(y <= .0031308 ? 12.92*y : 1.055*y**(1/2.4)-.055);
  });
  window.capture = times => {
    sum.fill(0);
    for (const t of times) {
      window.renderAt(t);
      ctx.fillStyle = 'black';
      ctx.fillRect(0,0,w,h);
      ctx.drawImage(film,0,0);
      if (times.length === 1) break;
      const rgba = ctx.getImageData(0,0,w,h).data;
      for (let i=0; i<rgba.length; i++) sum[i] += lin[rgba[i]];
    }
    if (times.length > 1) {
      const out = ctx.createImageData(w,h), k = 65535/times.length;
      for (let i=0; i<sum.length; i++) out.data[i] = srgb[Math.round(sum[i]*k)];
      ctx.putImageData(out,0,0);
    }
    return frame.toDataURL().split(',')[1];
  };
  return [w,h];
}
