const d=require('docx');
const {Document,Packer,Paragraph,TextRun,HeadingLevel,Table,TableRow,TableCell,WidthType,ShadingType,AlignmentType,LevelFormat,Footer,PageNumber}=d;
const F='Times New Roman';
const P=(t,o={})=>new Paragraph({spacing:{after:120,line:288},alignment:o.al||AlignmentType.JUSTIFIED,children:(Array.isArray(t)?t:[t]).map(x=>typeof x==='string'?new TextRun({text:x,font:F,size:24}):new TextRun({font:F,size:24,...x}))});
const H1=t=>new Paragraph({heading:HeadingLevel.HEADING_1,children:[new TextRun({text:t})]});
const H2=t=>new Paragraph({heading:HeadingLevel.HEADING_2,children:[new TextRun({text:t})]});
const B=t=>new Paragraph({numbering:{reference:'v',level:0},spacing:{after:80,line:288},alignment:AlignmentType.JUSTIFIED,children:(Array.isArray(t)?t:[t]).map(x=>typeof x==='string'?new TextRun({text:x,font:F,size:24}):new TextRun({font:F,size:24,...x}))});
function T(cab,filas,anchos){const W=anchos.reduce((a,b)=>a+b,0);
 const c=(t,w,h)=>new TableCell({width:{size:w,type:WidthType.DXA},shading:h?{type:ShadingType.CLEAR,fill:'2C4A6E',color:'auto'}:undefined,margins:{top:60,bottom:60,left:90,right:90},
   children:String(t).split('\n').map(s=>new Paragraph({spacing:{after:40},children:[new TextRun({text:s,font:F,size:19,bold:!!h,color:h?'FFFFFF':undefined})]}))});
 return new Table({width:{size:W,type:WidthType.DXA},columnWidths:anchos,rows:[new TableRow({tableHeader:true,children:cab.map((t,i)=>c(t,anchos[i],1))}),...filas.map(f=>new TableRow({children:f.map((t,i)=>c(t,anchos[i],0))}))]});}
function doc(titulo,sub,hijos){return new Document({creator:'Edward Cortés García',title:titulo,
 styles:{default:{document:{run:{font:F,size:24}}},paragraphStyles:[
  {id:'Title',name:'Title',basedOn:'Normal',run:{font:F,size:36,bold:true},paragraph:{spacing:{before:0,after:200},alignment:AlignmentType.CENTER}},
  {id:'Heading1',name:'Heading 1',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:F,size:30,bold:true,color:'2C4A6E'},paragraph:{spacing:{before:360,after:160},keepNext:true,outlineLevel:0}},
  {id:'Heading2',name:'Heading 2',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:F,size:26,bold:true},paragraph:{spacing:{before:240,after:120},keepNext:true,outlineLevel:1}}]},
 numbering:{config:[{reference:'v',levels:[{level:0,format:LevelFormat.BULLET,text:'•',alignment:AlignmentType.LEFT,style:{paragraph:{indent:{left:540,hanging:300}}}}]}]},
 sections:[{properties:{page:{size:{width:12240,height:15840},margin:{top:1440,bottom:1440,left:1440,right:1440}}},
  footers:{default:new Footer({children:[new Paragraph({alignment:AlignmentType.CENTER,children:[new TextRun({children:[PageNumber.CURRENT],font:F,size:20})]})]})},
  children:[new Paragraph({style:'Title',children:[new TextRun(titulo)]}),P(sub,{al:AlignmentType.CENTER}),...hijos]}]});}
module.exports={P,H1,H2,B,T,doc,Packer};
