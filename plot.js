export function createPlot(canvas) {
  const ctx = canvas.getContext('2d');
  const colors = ['#edc765','#80dfcc','#f29ba1'];
  let yaw=.55, pitch=.45, zoom=1, flat=false, result=null, drag=null;
  function draw() {
    const {width:w,height:h}=canvas.getBoundingClientRect();
    const dpr=devicePixelRatio || 1;
    canvas.width=Math.round(w*dpr); canvas.height=Math.round(h*dpr);
    ctx.setTransform(dpr,0,0,dpr,0,0);
    const scale=Math.min(w,h)*.36*zoom;
    function project([x,y,z]) {
      const u=x*Math.cos(yaw)-y*Math.sin(yaw), v=x*Math.sin(yaw)+y*Math.cos(yaw);
      return [w/2+scale*u,h/2-scale*(v*Math.sin(pitch)+z*Math.cos(pitch))];
    }
    function line(points,color,width=1,fill=false) {
      ctx.beginPath(); points.forEach(([x,y],i)=>i ? ctx.lineTo(x,y):ctx.moveTo(x,y));
      if(fill){ctx.closePath();ctx.fillStyle='#eeeeee28';ctx.fill();}
      ctx.lineWidth=width;ctx.strokeStyle=color;ctx.stroke();
    }
    function label(text,[x,y],color) {
      ctx.font='bold 15px sans-serif';ctx.fillStyle=color;
      ctx.fillText(text,Math.max(3,Math.min(w-ctx.measureText(text).width-4,x+7)),Math.max(17,Math.min(h-5,y-5)));
    }
    function ring(fn) {
      line(Array.from({length:97},(_,i)=>project(fn(i*Math.PI/48))), '#444444');
    }
    if(!flat){
      for(let j=-2;j<=2;j++){const t=j*Math.PI/6;ring(a=>[Math.cos(t)*Math.cos(a),Math.cos(t)*Math.sin(a),Math.sin(t)]);}
      for(let j=0;j<6;j++){const t=j*Math.PI/6;ring(a=>[Math.cos(a)*Math.cos(t),Math.cos(a)*Math.sin(t),Math.sin(a)]);}
      for(let i=0;i<3;i++){const axis=[0,0,0];axis[i]=1.18;const negative=axis.map(value=>-value);ctx.setLineDash([3,5]);line([project(negative),project([0,0,0])],'#626262');ctx.setLineDash([]);line([project([0,0,0]),project(axis)],'#777777');label('xyz'[i],project(axis),'#bbbbbb');}
      label('O',project([0,0,0]),'#fff');
    }
    if(!result)return;
    let vertices;
    if(flat){
      const [a,b,c]=result.coords;
      const diff=(p,q)=>p.map((x,i)=>x-q[i]);
      const u=diff(b,a),v=diff(c,a),length=Math.hypot(...u);
      const x=length ? u.reduce((s,t,i)=>s+t*v[i],0)/length:0;
      const y=length ? 2*result.area/length:Math.hypot(...v);
      vertices=[[0,0],[length,0],[x,y]].map(([i,j])=>[w/2+(i-(length+x)/3)*scale,h/2-(j-y/3)*scale]);
    }else vertices=result.coords.map(project);
    if(!flat){
      const origin=project([0,0,0]);
      for(let i=0;i<3;i++)line([origin,vertices[i],vertices[(i+1)%3]],colors[i],1,true);
    }
    line(vertices,'#eeeeee',2,true);
    vertices.forEach((p,i)=>{
      if(!flat)line([project([0,0,0]),p],colors[i],3);
      ctx.fillStyle=colors[i];ctx.beginPath();ctx.arc(...p,5,0,2*Math.PI);ctx.fill();
      label(result.words[i],p,colors[i]);
    });
  }
  canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY];};
  canvas.onpointermove=e=>{if(!drag||flat)return;yaw+=(e.clientX-drag[0])*.009;pitch+=(e.clientY-drag[1])*.009;drag=[e.clientX,e.clientY];draw();};
  canvas.onlostpointercapture=()=>{drag=null;};
  canvas.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.max(.45,Math.min(2,zoom*Math.exp(-e.deltaY*.001)));draw();},{passive:false});
  new ResizeObserver(draw).observe(canvas);
  return {show(r){result=r;draw();}, toggle(){flat=!flat;draw();return flat;}};
}
