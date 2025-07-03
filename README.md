cognitive 

## Architecture

```mermaid
%% ACT‑R high‑level architecture
flowchart LR
  subgraph Central
    G[Goal Buffer]:::buf
    IM[Imaginal Buffer]:::buf
    RET[Retrieval Buffer]:::buf
  end
  subgraph Perception
    VL[Visual-LOCATION Buffer]:::buf
    VO[Visual Buffer]:::buf
    AL[Aural-LOCATION Buffer]:::buf
    AO[Aural Buffer]:::buf
  end
  subgraph Action
    MAN[Manual Buffer]:::buf
    VOC[Vocal Buffer]:::buf
  end
  PROC((Procedural<br>Module)):::proc
  DECMEM[(Declarative<br>Memory)]:::mem
  ENV((Environment)):::env
  
  %% Data flows
  G --chunks--> PROC
  IM --chunks--> PROC
  VL --coords--> PROC
  VO --"objects"--> PROC
  AL --> PROC
  AO --> PROC
  RET --> PROC
  PROC --rule‑fire--> G
  PROC --rule‑fire--> IM
  PROC --recall req.--> RET
  PROC --actions--> VL & VO & MAN & VOC
  RET --retrieve--> DECMEM
  DECMEM --activation--> RET
  MAN --keypress / move--> ENV
  VOC --speech--> ENV
  ENV --stimuli--> VL & AL
  
  classDef buf fill:#ffd,border:1px solid #333,stroke-width:1px;
  classDef proc fill:#cfe,border:1px solid #333;
  classDef mem fill:#ccf,border:1px solid #333;
  classDef env fill:#eee,border:1px solid #333;
```
