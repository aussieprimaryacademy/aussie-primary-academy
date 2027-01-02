// APA optional post-download review prompt (pilot). No popup, no gate.
(function(){var s=document.currentScript;if(!s)return;var resource=s.dataset.resource||document.title,year=s.dataset.year||'',shown=false;
function ev(n){if(typeof gtag==='function')gtag('event',n,{resource_title:resource,year_level:year,source:'worksheet'});}
function dismissed(){try{return Date.now()- (+localStorage.getItem('apaReviewDismissed')||0)<2592e6;}catch(e){return false;}}
document.addEventListener('click',function(e){var a=e.target.closest('a[download],a[href$=".pdf"]');if(!a||shown||dismissed())return;shown=true;
var card=document.createElement('div');card.className='info-card';card.style.cssText='margin:16px 0;border:2px solid #7c5cbf;background:#f3efff';
var q=new URLSearchParams({resource:resource,year:year,source:'worksheet',return:location.pathname});
card.innerHTML='<h2>Download started 💛</h2><p>If this helps your child or class, a 30-second honest review helps other families find Aussie Primary Academy. Adults only — please do not include a child\'s details.</p><p><a class="btn btn-primary" data-review href="../reviews.html?'+q+'">Share feedback</a> <button type="button" class="btn btn-ghost" data-later>Maybe later</button></p>';
var row=a.closest('.action-row')||a;row.insertAdjacentElement('afterend',card);ev('review_prompt_view');
card.querySelector('[data-review]').addEventListener('click',function(){ev('review_prompt_click');});
card.querySelector('[data-later]').addEventListener('click',function(){try{localStorage.setItem('apaReviewDismissed',Date.now());}catch(e){}card.remove();ev('review_prompt_dismiss');});
});})();
