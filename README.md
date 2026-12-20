<p>
  <img src="assets/orbit.svg" width="100%" alt="Thanay Bodda, @thanay2007. A violet and coral orbital sculpture sits beside the wordmark.">
</p>

I'm an AI undergrad at **SVNIT** and a full-stack developer. I build tools for exploring unfamiliar code, serving ML models, and bringing 3D interactions into the browser.

**[Résumé](https://drive.google.com/drive/folders/1nutWEfVDLMc-x0GFgavIfWIWdKBs_poI?usp=sharing)** · **[Portfolio](https://thanay-bodda-portfolio.vercel.app/)** · **[LinkedIn](https://www.linkedin.com/in/thanay-bodda-b0972b170/)** · **[Repositories](https://github.com/thanay2007?tab=repositories)**

## Selected work

<p>
  <a href="https://modelserve-sigma.vercel.app/"><img src="assets/modelserve-preview.jpg" width="49%" alt="Open ModelServe, an ML inference server and latency lab"></a>
  <a href="https://github.com/thanay2007/Stride"><img src="assets/stride-preview.jpg" width="49%" alt="Explore Stride, a 3D footwear storefront demo"></a>
</p>

<table>
  <tr>
    <td align="center" width="100"><img src="assets/codelens.svg" width="74" height="74" alt=""></td>
    <td>
      <strong><a href="https://github.com/thanay2007/CodeLens">CodeLens</a></strong><br>
      Explore an unfamiliar GitHub repo through an interactive architecture map, a code tour, and answers that cite source lines.<br>
      <a href="https://codelens-tb.vercel.app/">Try CodeLens</a>
    </td>
  </tr>
  <tr>
    <td align="center" width="100"><img src="assets/modelserve.svg" width="74" height="74" alt=""></td>
    <td>
      <strong><a href="https://github.com/thanay2007/ModelServe">ModelServe</a></strong><br>
      An ONNX inference server that batches requests around deadlines. The latency lab lets you compare scheduling policies on the same traffic.<br>
      <a href="https://modelserve-sigma.vercel.app/">Try ModelServe</a>
    </td>
  </tr>
  <tr>
    <td align="center" width="100"><img src="assets/stride.svg" width="74" height="74" alt=""></td>
    <td>
      <strong><a href="https://github.com/thanay2007/Stride">Stride</a></strong><br>
      A running footwear storefront with a 3D shoe customizer, size inventory, and a retail console for demo orders.
    </td>
  </tr>
  <tr>
    <td align="center" width="100"><img src="assets/sentinel.svg" width="74" height="74" alt=""></td>
    <td>
      <strong><a href="https://github.com/thanay2007/Sentinel">Sentinel</a></strong><br>
      A multilingual sentiment dashboard for public social posts, with support for Gujarati, Hindi, English, and mixed-language writing.
    </td>
  </tr>
</table>

## A year on GitHub

<p>
  <img src="assets/contributions.svg" width="100%" alt="Thanay’s GitHub contribution calendar for the past year. Each tile represents a day. Brighter tiles indicate more contributions.">
</p>

## Toolkit

<p>
  <img src="assets/toolkit.svg" width="100%" alt="Interfaces with TypeScript, React, and Next.js. 3D and motion with Three.js, GSAP, and Lenis. Inference and data with Python, FastAPI, ONNX Runtime, and SQLite.">
</p>

## Research and campus work

My [movie recommendation research](https://github.com/thanay2007/DS-Research-Implementation) tests how re-ranking changes which movies people discover. My [portfolio](https://thanay-bodda-portfolio.vercel.app/) covers my work as Cloud Computing Lead at GDGC SVNIT.

## Under the hood

<details>
  <summary>How CodeLens keeps answers tied to source</summary>
  <p>Each analysis is pinned to a Git commit. The guide, file tree, and line citations all point to that version, so a later change to the default branch doesn't leave an old review pointing at the wrong code.</p>
</details>

<details>
  <summary>How ModelServe decides when to batch</summary>
  <p>It compares compatible requests against the earliest deadline and uses measured ONNX runtimes to estimate how long a batch will take. The latency lab replays the same workload with different schedulers so you can see the trade-offs.</p>
</details>

<details>
  <summary>What happens to a custom shoe in Stride</summary>
  <p>Pick a tint and add a short inscription in the 3D studio. The demo order stores a snapshot of that design so it stays attached to the order even if you edit your saved design later.</p>
</details>
