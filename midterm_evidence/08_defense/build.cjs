const pptxgen = require('pptxgenjs');
const rows = require('./slides.json');
const path = require('path');
const ppt = new pptxgen();
ppt.layout = 'LAYOUT_WIDE';
ppt.title = '学龄前儿童自适应对话 Agent · 中期答辩';
const rect = (s,x,y,w,h,color) => s.addShape(ppt.ShapeType.rect,{x,y,w,h,line:{transparency:100},fill:{color}});
const txt = (s,text,x,y,w,h,size,color,extra={}) => s.addText(text,{x,y,w,h,fontFace:'Microsoft YaHei',fontSize:size,color,margin:0,breakLine:false,...extra});
rows.forEach(([title,lines,time,notes],i)=>{
 const s = ppt.addSlide();
 s.background = {color:'F6F7F4'};
 rect(s,0,0,13.333,0.18,'00736C');
 txt(s,'浙江大学 SRTP  /  中期答辩',0.8,0.48,10,0.32,13,'00736C',{bold:true});
 txt(s,title,0.8,1.05,11.7,0.86,34,'132B2C',{bold:true});
 if(i===8){
  ['12月','1–2月','3–4月','5月'].forEach((m,j)=>txt(s,m,7.3+j*1.22,2.05,1.1,0.3,14,'536767',{align:'center'}));
 }
 lines.forEach((line,j)=>{
  const y=2.62+j*0.93;
  rect(s,0.8,y-0.05,11.73,0.72,'FFFFFF');
  rect(s,0.8,y-0.05,0.07,0.72,'00736C');
  txt(s,i===8?line.split('｜')[1]:line,1.08,y,11.2,0.60,i===8?18:20,'132B2C',{valign:'mid'});
  if(i===8)rect(s,7.36+j*1.22,y+0.14,1,0.28,'00736C');
 });
 txt(s,String(i+1),11.9,7.04,0.6,0.25,12,'536767',{align:'right'});
 s.addNotes(notes);
});
ppt.writeFile({fileName:path.join(__dirname,'中期答辩.pptx')});
