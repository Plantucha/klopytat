// Copyright 2026 Michal Planicka
// SPDX-License-Identifier: Apache-2.0
// Dead time: plan 3, section 6. Positions are samples at 130 Hz. 150 ms = 19.5 samples.
export const TOL=19.5;
export function spans(A,gap=1300){const o=[];if(!A.length)return o;let s=A[0][0],p=s;for(const[a]of A){if(a-p>gap){o.push([s,p]);s=a}p=a}o.push([s,p]);return o}
export function inSpan(S,p){let a=0,b=S.length-1;while(a<=b){const m=(a+b)>>1;if(p<S[m][0]-TOL)b=m-1;else if(p>S[m][1]+TOL)a=m+1;else return true}return false}
// one to one, both lists sorted; returns the count, and the index of the partner in `to` if given
export function match(a,q,to){let i=0,j=0,n=0;if(to)to.fill(-1);while(i<a.length&&j<q.length){const d=q[j]-a[i];if(Math.abs(d)<=TOL){
  const d2=j+1<q.length?Math.abs(q[j+1]-a[i]):1e9,d3=i+1<a.length?Math.abs(q[j]-a[i+1]):1e9;if(d2<Math.abs(d)&&d2<=d3){j++;continue}if(d3<Math.abs(d)){i++;continue}
  if(to)to[i]=j;n++;i++;j++}else if(d<0)j++;else i++}return n}
export function labelled(S,a,b){let t=0;for(const[s,e]of S){if(e<=a)continue;if(s>=b)break;t+=Math.min(b,e)-Math.max(a,s)}return t}
