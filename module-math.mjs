// Deterministic visual models, not cryptographic implementations.
export function kemCoefficient(delta, bit=1) {
  const q=3329;
  const x=((1665*bit+delta)%q+q)%q;
  return {x, bit:Math.floor((2*x+1664)/q)%2};
}

export function dsaBucket(delta) {
  const x=1248+delta;
  return {x, bucket:Math.floor((x+50)/100)};
}

if (typeof document!=='undefined') {
  const zh=document.documentElement.lang.startsWith('zh');
  for (const box of document.querySelectorAll('[data-module-model]')) {
    const slider=box.querySelector('[data-module-slider]');
    const output=box.querySelector('[data-module-readout]');
    const deltaLabel=box.querySelector('[data-module-delta]');
    const pin=box.querySelector('.module-pin');
    const kem=box.dataset.moduleModel==='kem';
    function paint() {
      const delta=Number(slider.value);
      const result=kem?kemCoefficient(delta):dsaBucket(delta);
      const percentage=100*(delta-Number(slider.min))/(Number(slider.max)-Number(slider.min));
      pin.style.left=percentage+'%';
      deltaLabel.value=(delta>=0?'+':'')+delta;
      const label=kem?(zh?'比特':'bit'):(zh?'桶':'bucket');
      const classification=kem?result.bit:result.bucket;
      output.value=`${result.x} → ${label} ${classification}`;
      slider.setAttribute('aria-valuetext',`${deltaLabel.value}; ${output.value}`);
    }
    slider.addEventListener('input',paint);
    slider.disabled=false;
    paint();
  }
}
