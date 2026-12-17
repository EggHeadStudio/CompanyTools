// A descriptive Turkish subtitle is legitimately phrased as a question.
const QUESTION_SOURCE='How personal information is handled in the current static, local-first validation build.';
const QUESTION_VALUE='Mevcut statik, öncelikli yerel doğrulama yapısında kişisel bilgiler nasıl işlenir?';
export function catalogEncodingProblem(source,value,locale){
 if(/\uFFFD|\?{2,}|\p{L}\?\p{L}/u.test(value))return true;
 const excess=(value.match(/\?/g)||[]).length>(source.match(/\?/g)||[]).length;
 return excess&&!(locale==='tr'&&source===QUESTION_SOURCE&&value===QUESTION_VALUE);
}
export function headerLayoutProblems(root=document){
 const left=root.querySelector('.app-topbar .topbar-left'),right=root.querySelector('.app-topbar .topbar-right');
 if(!left||!right)return [];
 const overlaps=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1;
 const problems=[];
 if(overlaps(left.getBoundingClientRect(),right.getBoundingClientRect()))problems.push('brand/breadcrumb overlaps actions');
 const children=[...right.children].filter(e=>e.getClientRects().length);
 for(let i=0;i<children.length;i++)for(let j=i+1;j<children.length;j++)if(overlaps(children[i].getBoundingClientRect(),children[j].getBoundingClientRect()))problems.push(`header actions ${i}/${j} overlap`);
 return problems;
}
