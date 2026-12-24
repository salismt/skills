import React from "react";
import {AbsoluteFill, Composition, OffthreadVideo, registerRoot, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import clock from "./timing.json";

function Study({headline, edition, accent}) {
  const {width, durationInFrames} = useVideoConfig();
  const phase = useCurrentFrame() / durationInFrames;
  const unit = width / 960;
  const lift = 7 * Math.cos(2 * Math.PI * phase);
  return <AbsoluteFill style={{backgroundColor:"#f0eee6",color:"#302044",fontFamily:"Helvetica Neue,Arial,sans-serif"}}>
    {clock.plate ? <OffthreadVideo src={staticFile("plate.mp4")} muted/> :
      ["#472475","#7654b5","#a184e8",accent,"#ff9855","#ffc184"].map((color,i) =>
        <div key={i} style={{position:"absolute",left:"49%",top:"50%",width:"35%",height:86*unit,
          borderRadius:50*unit,background:color,transform:"translateY(-50%) rotate("+(30*i+360*phase)+"deg)"}}/>)}
    <div style={{position:"absolute",left:"6%",top:"10%",font:"600 "+14*unit+"px monospace",letterSpacing:".14em"}}>{edition}</div>
    <h1 style={{position:"absolute",left:"6%",top:"33%",margin:0,fontSize:82*unit,letterSpacing:"-.065em",
      whiteSpace:"pre-line",lineHeight:.88,transform:"translateY("+(lift-7)*unit+"px)"}}>{headline}</h1>
  </AbsoluteFill>;
}

registerRoot(() => <Composition id="Studio" component={Study}
  width={clock.width} height={clock.height} fps={clock.fps}
  durationInFrames={Math.round(clock.fps*clock.duration)}
  defaultProps={{headline:"Soft\nspring",edition:"FORM STUDY / 01",accent:"#ed532c"}} />);
