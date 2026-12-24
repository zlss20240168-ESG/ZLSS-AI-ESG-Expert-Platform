const english=document.documentElement.lang==='en';
const langPrefix=english?'/en/':'/';
const L=(zh,en)=>english?en:zh;
// Existing hash links continue to work, while all navigation now uses stable crawlable routes.
function legacyRoute(){
 const hash=location.hash.slice(1); if(!hash)return;
 const paths=['home','services','faqs','experts','order','inquiry','submitted','referral'];
 const target=hash.startsWith('svc-')?'services':hash;
 if(!paths.includes(target))return;
 const destination=langPrefix+(target==='home'?'':target+'/');
 if(location.pathname!==destination){
  const to=new URL(destination,location.origin);to.search=location.search;if(hash.startsWith('svc-'))to.hash=hash;
  location.replace(to.href);
 }
}
legacyRoute(); window.addEventListener('hashchange',legacyRoute);
// Preserve the referral code and other query parameters without putting them into canonical URLs.
for(const a of document.querySelectorAll('a[href^="/"]')){
 const to=new URL(a.getAttribute('href'),location.origin);
 if(to.origin!==location.origin)continue;
 for(const [name,value] of new URLSearchParams(location.search))if(!to.searchParams.has(name))to.searchParams.append(name,value);
 if(a.hasAttribute('data-language-link')&&location.hash.startsWith('#svc-'))to.hash=location.hash;
 a.href=to.href;
}
const faqList=document.getElementById('faq-list');
if(faqList){
 const groups=document.getElementById('filters'),search=document.getElementById('search'),count=document.getElementById('count');
 const answers=[...faqList.querySelectorAll('details')];const all=L('全部','All');let selected=all;
 for(const value of [all,...new Set(answers.map(a=>a.dataset.faqGroup))]){
  const b=document.createElement('button');b.type='button';b.textContent=value;b.addEventListener('click',()=>{selected=value;render()});groups.append(b)
 }
 function render(){const term=search.value.trim().toLowerCase();let n=0;for(const a of answers){const show=(selected===all||a.dataset.faqGroup===selected)&&a.textContent.toLowerCase().includes(term);a.hidden=!show;if(show)n++}
 count.textContent=L('找到 '+n+' 題',n+' questions found');
 for(const b of groups.children){const on=b.textContent===selected;b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))}
 }search.addEventListener('input',render);render();
}

/* Referral tracking and native email form */
const bookingForm=document.getElementById('booking-form');
const referralKey='zlss-esg-referral-code';
function validReferral(value){return /^\d{3}$/.test(value||'')&&Number(value)>=1&&Number(value)<=999?value:''}
const referralParam=validReferral(new URLSearchParams(location.search).get('ref'));
let storedReferral='';
try{if(referralParam)sessionStorage.setItem(referralKey,referralParam);storedReferral=validReferral(sessionStorage.getItem(referralKey))}catch{}
const trackedReferral=referralParam||storedReferral;
if(trackedReferral&&bookingForm){
 document.getElementById('booking-ref').value=trackedReferral;
 document.getElementById('booking-ref-source').value=trackedReferral;
 document.getElementById('booking-ref-help').hidden=false;

}
const note=document.getElementById('ref-note');
if(trackedReferral&&note){note.hidden=false;note.textContent=L('您的推薦碼：'+trackedReferral+'，已自動帶入訂購表單。','Your referral code: '+trackedReferral+'. It will be added to the booking form.');}
if(bookingForm){
const urgency=document.getElementById('booking-urgency'),bookingDate=document.getElementById('booking-date'),deadline=document.getElementById('booking-deadline'),deliverable=document.getElementById('booking-deliverable');
const plan=document.getElementById('booking-plan');
const dt=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Taipei',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());
const part=t=>dt.find(p=>p.type===t).value;
const today=part('year')+'-'+part('month')+'-'+part('day');
bookingDate.min=today; deadline.min=today;
function withinThreeDays(value){return value&&((Date.parse(value+'T00:00:00Z')-Date.parse(today+'T00:00:00Z'))/86400000)<3}
function updateBooking(){
 if(withinThreeDays(bookingDate.value)||withinThreeDays(deadline.value))urgency.value='急件（大師價）';
 const urgent=urgency.value==='急件（大師價）';
 document.getElementById('booking-urgent-note').hidden=!urgent;
 deadline.required=urgent;deliverable.required=urgent;
 document.getElementById('deadline-label').textContent=urgent?'*':L("（選填）","(optional)");
 document.getElementById('deliverable-label').textContent=urgent?'*':L("（選填）","(optional)");
 // Only the three approved order packages remain. Never silently select a different plan.
 const trial=plan.options[1];
 trial.disabled=urgent;
 if(urgent&&plan.selectedIndex===1)plan.value='';
}
[urgency,bookingDate,deadline,plan].forEach(el=>el.addEventListener('change',updateBooking));
document.getElementById('booking-method').addEventListener('change',()=>{const phone=document.getElementById('booking-phone');phone.required=document.getElementById('booking-method').value==='電話';phone.closest('.booking-field').querySelector('.booking-optional').textContent=phone.required?'*':L("（選填）","(optional)");});
bookingForm.addEventListener('submit',e=>{
 updateBooking();
 if(!bookingForm.checkValidity()){e.preventDefault();bookingForm.reportValidity();return;}
 document.getElementById('booking-submit').disabled=true;
 document.getElementById('booking-status').textContent=L("正在送出，請完成郵件服務的安全驗證（如出現）。","Submitting. Complete email-service security verification if prompted.");
});
window.addEventListener('pageshow',()=>{document.getElementById('booking-submit').disabled=false;document.getElementById('booking-status').textContent=L("送出前請確認資料正確。這不是付款或預約確認。","Please confirm your details before submitting. This is not a payment or appointment confirmation.");});
updateBooking();



}
document.querySelectorAll('[data-clear-referral]').forEach(button=>button.addEventListener('click',()=>{
 try{sessionStorage.removeItem(referralKey)}catch{}
 const here=new URL(location.href);here.searchParams.delete('ref');history.replaceState(null,'',here.href);
 for(const link of document.querySelectorAll('a[href]')){
  const to=new URL(link.href,location.origin);
  if(to.origin===location.origin&&to.searchParams.has('ref')){to.searchParams.delete('ref');link.href=to.href}
 }
 for(const id of ['booking-ref','booking-ref-source','referral-code']){const e=document.getElementById(id);if(e)e.value=''}
 for(const id of ['booking-ref-help','ref-note','referral-result']){const e=document.getElementById(id);if(e)e.hidden=true}
 const status=document.getElementById('referral-clear-status');if(status)status.textContent=L('已清除本分頁推薦碼。','Referral code cleared for this tab.');
}));

if(document.getElementById("referral-generator")){
/* Existing referral-code link generator */
const referralGenerator=document.getElementById('referral-generator');
const referralInput=document.getElementById('referral-code');
const referralOutput=document.getElementById('referral-link');
const referralResult=document.getElementById('referral-result');
const referralError=document.getElementById('referral-error');
const referralStatus=document.getElementById('referral-status');
const referralTest=document.getElementById('referral-test');
const referralCopy=document.getElementById('referral-copy');
const canonicalHome='https://zlss-esg-expert-platform.zlss20240168.chatgpt.site'+langPrefix;
function makeReferralLink(code){
 if(!validReferral(code))return '';
 const url=new URL(canonicalHome);url.searchParams.set('ref',code);return url.href;
}
function makeReferralTestLink(code){
 if(!validReferral(code))return '';
 const url=new URL(langPrefix+'inquiry/',location.origin);url.searchParams.set('ref',code);return url.href;
}
function clearReferralResult(){
 referralResult.hidden=true;referralOutput.value='';referralStatus.textContent='';referralTest.removeAttribute('href');referralCopy.disabled=true;
}
function setReferralError(message){
 referralError.textContent=message;referralError.hidden=!message;referralInput.setAttribute('aria-invalid',message?'true':'false');
}
referralInput.addEventListener('input',()=>{clearReferralResult();setReferralError('');});
referralGenerator.addEventListener('submit',event=>{
 event.preventDefault();
 const code=referralInput.value.trim();
 const url=makeReferralLink(code);
 if(!url){clearReferralResult();setReferralError(L("請輸入 001～999 的三位數推薦碼，例如 001 或 168。","Enter a three-digit referral code from 001 to 999, such as 001 or 168."));referralInput.focus();return;}
 setReferralError('');referralInput.value=code;referralOutput.value=url;referralTest.href=makeReferralTestLink(code);referralCopy.disabled=false;referralResult.hidden=false;referralStatus.textContent=L("已產生推薦連結，可複製後分享。","Your referral link is ready to copy and share.");
});
function selectReferralOutput(){referralOutput.focus();referralOutput.select();referralOutput.setSelectionRange(0,referralOutput.value.length);}
referralOutput.addEventListener('click',selectReferralOutput);
referralCopy.addEventListener('click',async()=>{
 const value=referralOutput.value;if(!value)return;
 let copied=false;
 try{if(navigator.clipboard&&navigator.clipboard.writeText){await navigator.clipboard.writeText(value);copied=true;}}catch{}
 if(!copied){selectReferralOutput();try{copied=document.execCommand('copy');}catch{}}
 referralStatus.textContent=copied?L("已複製！可以直接貼到 LINE 或 Email。","Copied! Paste the link into LINE or email."):L("已選取網址，請使用複製功能或 Ctrl+C（Mac：⌘C）。","Link selected. Copy it with your browser or Ctrl+C (Mac: Command+C).");
});
clearReferralResult();


}
if (document.getElementById("video-player")){
// The three carousel buttons use exactly the same IDs as the three YouTube links below.
const videoIds=['cYRTt4Xi7m0','wmWwgB4k-SA','x_O6fHDfh00'];
const videoFrame=document.getElementById('video-player');
const videoStart=document.getElementById('video-start');
const videoMessage=document.getElementById('video-message');
const videoButtons=[...document.querySelectorAll('[data-video-index]')];
let videoPlayer=null,videoReady=false,videoInitialized=false,videoIndex=0,resumeOnHome=false;
function isVideoHome(){return Boolean(document.getElementById('home'))}
function selectVideoIndex(index){if(index>=0&&index<videoIds.length){videoIndex=index;videoButtons.forEach((button,i)=>button.setAttribute('aria-pressed',String(i===index)))}}
function showVideoMessage(message){videoMessage.textContent=message;videoMessage.hidden=!message}
function embedVideo(index){
  const url=new URL('https://www.youtube-nocookie.com/embed/'+videoIds[index]);
  url.searchParams.set('autoplay','0');
  url.searchParams.set('playsinline','1');
  url.searchParams.set('controls','1');
  url.searchParams.set('rel','0');
  url.searchParams.set('enablejsapi','1');
  if(location.protocol==='https:'||location.protocol==='http:')url.searchParams.set('origin',location.origin);
  videoFrame.src=url.toString();
}
function initVideoCarousel(){
  if(videoInitialized||!isVideoHome())return;
  videoInitialized=true;
  embedVideo(videoIndex);
  window.onYouTubeIframeAPIReady=function(){
    videoPlayer=new YT.Player('video-player',{
      events:{
        onReady:function(event){
          videoReady=true;videoStart.disabled=false;
          event.target.setVolume(15);
          event.target.unMute();
          // Load the selected ID directly; a separate playlist can override the initial film.
          if(isVideoHome())event.target.loadVideoById(videoIds[videoIndex],0);
          else event.target.cueVideoById(videoIds[videoIndex],0);
        },
        onStateChange:function(event){
          if(event.data===YT.PlayerState.PLAYING){
            if(!isVideoHome()){event.target.pauseVideo();return;}
            const actualId=event.target.getVideoData()?.video_id;
            const index=videoIds.indexOf(actualId);
            if(index>=0)selectVideoIndex(index);
            videoStart.hidden=true;showVideoMessage('');
          }else if(event.data===YT.PlayerState.ENDED){
            const actualIndex=videoIds.indexOf(event.target.getVideoData()?.video_id);
            const nextIndex=((actualIndex>=0?actualIndex:videoIndex)+1)%videoIds.length;
            selectVideoIndex(nextIndex);
            if(isVideoHome())event.target.loadVideoById(videoIds[nextIndex],0);
            else event.target.cueVideoById(videoIds[nextIndex],0);
          }else if(event.data===YT.PlayerState.PAUSED||event.data===YT.PlayerState.CUED){
            videoStart.hidden=false;
          }
        },
        onAutoplayBlocked:function(){
          videoStart.hidden=false;videoStart.disabled=false;
          showVideoMessage(L("瀏覽器已阻擋有聲自動播放，點一下「播放影片」即可開始。","Your browser blocked autoplay with sound. Select Play video to begin."));
        },
        onError:function(){
          videoStart.hidden=false;
          showVideoMessage(L("若影片無法在網站內播放，請使用下方 YouTube 連結觀看。","If the video cannot play here, use the YouTube links below."));
        }
      }
    });
  };
  if(window.YT&&typeof YT.Player==='function')window.onYouTubeIframeAPIReady();
  else{
    const script=document.createElement('script');
    script.src='https://www.youtube.com/iframe_api';script.async=true;
    script.onerror=function(){videoStart.hidden=true;showVideoMessage(L("您可直接使用播放器的播放鍵，或在 YouTube 開啟影片。","Use the player’s play button or open the video on YouTube."));};
    document.head.append(script);
  }
}
videoButtons.forEach((button,index)=>button.addEventListener('click',function(){
  selectVideoIndex(index);
  if(videoReady&&videoPlayer){videoPlayer.loadVideoById(videoIds[index],0);}
  else if(videoInitialized)embedVideo(index);
}));
videoStart.addEventListener('click',function(){
  if(videoReady&&videoPlayer)videoPlayer.playVideo();
});
window.addEventListener('hashchange',function(){
  if(isVideoHome()){
    initVideoCarousel();
    if(videoReady&&videoPlayer&&resumeOnHome){videoPlayer.playVideo();resumeOnHome=false;}
  }else if(videoReady&&videoPlayer){
    resumeOnHome=videoPlayer.getPlayerState()===YT.PlayerState.PLAYING;
    videoPlayer.pauseVideo();
  }
});
initVideoCarousel();
}
