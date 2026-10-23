// Local inspection of the actual sculpt geometry; no projected source texture.
const canvas=document.querySelector('#sculpt'),status=document.querySelector('#viewer-status');
const gl=canvas.getContext('webgl2',{antialias:true,preserveDrawingBuffer:true});
let yaw=Math.PI/4,pitch=0,distance=2.15,count=0,drag=null,current='',serial=0;
function shader(type,source){const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;}
async function start(){
 if(!gl)throw Error('WebGL2 is required to rotate this mesh. The Blender and GLB downloads remain available.');
 const program=gl.createProgram();
 gl.attachShader(program,shader(gl.VERTEX_SHADER,`#version 300 es
 precision highp float;
 in vec3 position;in vec3 normal;uniform vec4 view;uniform float aspect;out vec3 n;
 vec3 rotateView(vec3 p){float c=cos(view.x),s=sin(view.x);float x=c*p.x-s*p.y,d=s*p.x+c*p.y;return vec3(x,cos(view.y)*p.z-sin(view.y)*d,sin(view.y)*p.z+cos(view.y)*d);}
 void main(){vec3 p=rotateView(position-vec3(0.,0.,.67));float d=view.z+p.z;gl_Position=vec4(p.x*2.9/aspect,p.y*2.9,1.020202*d-.2020202,d);n=rotateView(normal);}`));
 gl.attachShader(program,shader(gl.FRAGMENT_SHADER,`#version 300 es
 precision highp float;in vec3 n;out vec4 color;
 void main(){vec3 nn=normalize(n);float light=.22+.68*max(0.,dot(nn,normalize(vec3(-.6,.8,-.6))))+.13*max(0.,dot(nn,normalize(vec3(.8,.1,-.3))));color=vec4(pow(vec3(.72,.66,.55)*light,vec3(.65)),1.);}`));
 gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));gl.useProgram(program);
 const vao=gl.createVertexArray();gl.bindVertexArray(vao);
 const buffers={};for(const name of ['position','normal']){buffers[name]=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffers[name]);const loc=gl.getAttribLocation(program,name);gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,3,gl.FLOAT,false,0,0);}
 const indices=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,indices);gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);
 const view=gl.getUniformLocation(program,'view'),aspect=gl.getUniformLocation(program,'aspect');
 function draw(){const rect=canvas.getBoundingClientRect(),ratio=Math.min(devicePixelRatio,2);const w=Math.round(rect.width*ratio),h=Math.round(rect.height*ratio);if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}gl.viewport(0,0,w,h);gl.clearColor(.062,.157,.125,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.uniform4f(view,yaw,pitch,distance,0);gl.uniform1f(aspect,w/h);if(count)gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_INT,0);canvas.dataset.yaw=yaw.toFixed(5);canvas.dataset.pitch=pitch.toFixed(5);canvas.dataset.distance=distance.toFixed(4);canvas.dataset.glError=String(gl.getError());}
 async function load(key){const request=++serial;current=key;canvas.dataset.ready='false';status.textContent='Loading sculpt…';const r=await fetch(`${key}/mesh.json`);if(!r.ok)throw Error(`Mesh request failed: ${r.status}`);const mesh=await r.json();if(request!==serial)return;for(const [name,values] of [['position',mesh.positions],['normal',mesh.normals]]){gl.bindBuffer(gl.ARRAY_BUFFER,buffers[name]);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(values),gl.STATIC_DRAW);}gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,indices);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint32Array(mesh.indices),gl.STATIC_DRAW);count=mesh.indices.length;yaw=Math.PI/4;pitch=0;distance=2.15;draw();canvas.dataset.ready='true';canvas.dataset.variant=key;status.textContent='Drag to rotate · scroll or use +/− to zoom · arrow keys rotate';document.querySelectorAll('[data-variant]').forEach(el=>el.hidden=el.dataset.variant!==key);}
 canvas.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId);canvas.focus();});
 canvas.addEventListener('pointermove',e=>{if(!drag)return;yaw+=(e.clientX-drag.x)*.008;pitch=Math.max(-.8,Math.min(.8,pitch+(e.clientY-drag.y)*.006));drag={x:e.clientX,y:e.clientY};draw();});
 for(const event of ['pointerup','pointercancel'])canvas.addEventListener(event,()=>{drag=null;});
 canvas.addEventListener('wheel',e=>{e.preventDefault();distance=Math.max(1.15,Math.min(4,distance+e.deltaY*.002));draw();},{passive:false});
 canvas.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','-','='].includes(e.key))return;e.preventDefault();if(e.key==='ArrowLeft')yaw-=.13;if(e.key==='ArrowRight')yaw+=.13;if(e.key==='ArrowUp')pitch=Math.max(-.8,pitch-.1);if(e.key==='ArrowDown')pitch=Math.min(.8,pitch+.1);if(e.key==='+'||e.key==='=')distance=Math.max(1.15,distance-.15);if(e.key==='-')distance=Math.min(4,distance+.15);draw();});
 document.querySelectorAll('[data-angle]').forEach(b=>b.addEventListener('click',()=>{yaw=Number(b.dataset.angle)*Math.PI/180;pitch=0;draw();}));
 document.querySelector('#zoom-in').addEventListener('click',()=>{distance=Math.max(1.15,distance-.2);draw();});document.querySelector('#zoom-out').addEventListener('click',()=>{distance=Math.min(4,distance+.2);draw();});
 document.querySelector('#body').addEventListener('change',e=>load(e.target.value).catch(fail));new ResizeObserver(draw).observe(canvas);await load(document.querySelector('#body').value);
}
function fail(e){status.textContent=e.message;canvas.dataset.failure=e.message;}
start().catch(fail);
