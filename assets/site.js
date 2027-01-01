
(function(){
var root=document.documentElement;
function setTheme(t){root.setAttribute('data-theme',t);try{localStorage.setItem('cc-theme',t);}catch(e){}
var b=document.querySelector('.theme-toggle');if(b){b.setAttribute('aria-label',t==='dark'?'Switch to light theme':'Switch to dark theme');}}
var saved=null;try{saved=localStorage.getItem('cc-theme');}catch(e){}
if(saved){setTheme(saved);}else if(window.matchMedia&&window.matchMedia('(prefers-color-scheme: light)').matches){setTheme('light');}else{setTheme('dark');}
document.addEventListener('DOMContentLoaded',function(){
var b=document.querySelector('.theme-toggle');
if(b){b.addEventListener('click',function(){setTheme(root.getAttribute('data-theme')==='dark'?'light':'dark');});}
var m=document.querySelector('.menu-btn'),n=document.querySelector('nav.main');
if(m&&n){m.addEventListener('click',function(){var open=n.classList.toggle('open');m.setAttribute('aria-expanded',open?'true':'false');});}
var y=document.getElementById('year');if(y){y.textContent=new Date().getFullYear();}
});
})();
