<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="100%" alt="Tasnim Hassan. Data and AI systems, tested on real data. Built by someone who spent nearly four years on the business side of the numbers. 52 of 52 branch checks matched Apache's own records. 359,699 live posts streamed through Kafka and Databricks. 3.5 times fewer reviews per late order caught than at random. A £120M+ revenue portfolio reported on to a CFO.">
</picture>

**[Portfolio](https://tasnimrh.github.io)** &nbsp;·&nbsp; [LinkedIn](https://www.linkedin.com/in/tasnimhassan/) &nbsp;·&nbsp; [Email](mailto:tasnim.hassan@mail.mcgill.ca) &nbsp;·&nbsp; [Resume](https://tasnimrh.github.io/Tasnim_Hassan_Resume.pdf)

<br>

<a href="https://tasnimrh.github.io/work/origin/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/origin-dark.svg">
    <img src="assets/origin-light.svg" width="100%" alt="Origin, completed for Atlassian Codegeist 2026: a Jira app with an AI agent that traces a fixed bug to its cause, then to every release and branch still carrying it. On a real ZooKeeper bug it found a 2019 cause, 22 affected releases and one branch, 3.8, still missing the fix. 52 of 52 branch checks matched Apache's records.">
  </picture>
</a>

[Code](https://github.com/tasnimrh/origin) · [Demo (3:51)](https://youtu.be/iX6mPUb9zM4) · [Case study](https://tasnimrh.github.io/work/origin/) · TypeScript, Atlassian Forge, Model Context Protocol · solo

<a href="https://tasnimrh.github.io/work/brand-pulse/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brandpulse-dark.svg">
    <img src="assets/brandpulse-light.svg" width="100%" alt="Brand Pulse: most brand-sentiment demos count mentions and stop; this one streams live Bluesky posts through Kafka into Databricks and audits every alert. In one evening, 359,699 posts gave 2,668 brand matches; ignoring links cut that to 1,824 and removed a false alert; removing bots and ads left 1,521 real mentions.">
  </picture>
</a>

[Code](https://github.com/tasnimrh/brand-pulse) · [How it differs](https://github.com/tasnimrh/brand-pulse#how-this-differs-from-the-usual-version) · [Case study](https://tasnimrh.github.io/work/brand-pulse/) · Kafka, Avro, PySpark, Databricks, Delta Lake · solo

<a href="https://pricecheck-app.pages.dev/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/pricecheck-dark.svg">
    <img src="assets/pricecheck-light.svg" width="100%" alt="Price Check, ongoing: a network of AI agents compares the price files US hospitals must publish by law. Listed cash prices for the same back MRI run from $449 for the cheapest 10% of hospitals to $3,830 for the priciest 10%. 40 of 40 test prices matched an independent check. 674 hospitals covered so far.">
  </picture>
</a>

**Ongoing** · [Try it live](https://pricecheck-app.pages.dev/) · JavaScript, AI agents · solo

<a href="https://tasnimrh.github.io/work/olist-late-delivery/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/olist-dark.svg">
    <img src="assets/olist-light.svg" width="100%" alt="Late-delivery risk: ranks e-commerce orders by their risk of arriving late, using only what is known at approval. Reviewing the riskiest 10% of orders catches 36.1% of late deliveries, 6.8 reviews per late order caught against 24 at random.">
  </picture>
</a>

[My notebook](https://github.com/JustJay7/olist-late-delivery/blob/main/notebooks/05_fine_tune.ipynb) · [Team repository](https://github.com/JustJay7/olist-late-delivery) · [Production system](https://github.com/JustJay7/olist-late-delivery-mlops) · [Case study](https://tasnimrh.github.io/work/olist-late-delivery/) · McGill, team of seven

<a href="https://tasnimrh.github.io/work/skillguard/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/skillguard-dark.svg">
    <img src="assets/skillguard-light.svg" width="100%" alt="SkillGuard: runs a skill an AI agent wrote for itself in a sandbox and blocks the install when it misbehaves. A static scanner rated an unsafe skill safe; at runtime it attempted 13 private-file reads, all denied, and SkillGuard blocked it. 821 model calls for $0.48.">
  </picture>
</a>

[Code](https://github.com/JustJay7/skillguard) · [Demo (2:44)](https://youtu.be/eZ9NVyEEMAI) · [Case study](https://tasnimrh.github.io/work/skillguard/) · built with [Jay Malhotra](https://github.com/JustJay7), Nebius x NVIDIA Global AI Hackathon

### How I work

<table>
  <tr>
    <td width="30%"><b>Real data is the test.</b></td>
    <td>Brand Pulse passed 45 unit tests, then live data broke it three ways: bot traffic, song links counted as mentions, and streams that never ended. I found each one by reading the evidence, and measured each fix.</td>
  </tr>
  <tr>
    <td width="30%"><b>A metric should price the decision.</b></td>
    <td>The Olist model is judged on what operations pays: 6.8 reviews for every late order caught, against 24 at random. Not just a model score.</td>
  </tr>
  <tr>
    <td width="30%"><b>Trust behaviour, not labels.</b></td>
    <td>A static scanner rated an AI skill safe. Run in a sandbox, it tried to read a private file 13 times. SkillGuard watches what code does.</td>
  </tr>
  <tr>
    <td width="30%"><b>Build for the person who acts on it.</b></td>
    <td>I spent nearly four years handing numbers to a CFO and the heads of seven cost centres. I know which outputs get used and which get ignored, so I build for the first kind.</td>
  </tr>
</table>

### In progress

<table>
  <tr>
    <td><b>Price&nbsp;Check</b></td>
    <td><b>Cognizant Open Agentic Web Challenge, solo builder.</b> Compares what US hospitals charge for the same care. It covers 674 hospitals so far, and I am still adding more.</td>
  </tr>
  <tr>
    <td><b>Novartis&nbsp;capstone</b></td>
    <td><b>McGill MMA, team lead and solutions architect.</b> A sales analytics proof of concept for Novartis Pharma Canada. I own the solution architecture, the scope and the statement of work, and I am the single point of contact for the client.</td>
  </tr>
</table>

### Background

- **McGill University, Desautels**: Master of Management in Analytics (2026 to 2027), GPA 4.0, Entrance Scholarship
- **Informa PLC**, London (2022 to 2025): three roles in commercial finance, including Interim Business Controller. Owned P&L and forecasting for a £120M+ revenue portfolio, assessed credit risk and set credit limits, engineered financial models, delivered a 3-day IFRS close and improved forecast accuracy by 30%.
- **Assembly Global (Stagwell)**, London (2022): Finance Associate, managing risk and multi-entity reconciliations with Sage and Refinitiv
- **KPMG UK**, London (2021): Consulting Summer Intern, assessing market and liquidity risk with consultants, plus benchmarking for client transformation work
- **De Montfort University**: BA (Hons) Business Management and Finance, First-Class Honours, top of cohort in major

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/toolkit-dark.svg">
  <img src="assets/toolkit-light.svg" width="100%" alt="Toolkit. AI and ML: Python, pandas, NumPy, PyTorch, scikit-learn, LLM APIs, LangGraph, RAG, AI agents, MCP, R. Data engineering: SQL, Spark, Kafka, Databricks, Delta Lake, Avro, MLflow, Prefect. Cloud and tooling: AWS, Confluent Cloud, Docker, Git, TypeScript, JavaScript. Analytics and BI: Power BI, Tableau, Matplotlib, Advanced Excel. Business systems: SAP, TM1, Salesforce. Credentials: Machine Learning Specialization, Stanford and DeepLearning.AI, Agile with Atlassian Jira, Databricks Fundamentals, Databricks Generative AI, AWS Cloud Practitioner Essentials.">
</picture>

Always glad to talk data platforms, applied AI, or the decisions they feed: [LinkedIn](https://www.linkedin.com/in/tasnimhassan/) or [email](mailto:tasnim.hassan@mail.mcgill.ca).
