# When Humanity Began to Compete for Intelligence

## — A Historical Audit of Science, Capital, and National Compute Strategies

**English title:** When Humanity Began to Compete for Intelligence: A Historical Audit of Science, Capital, and National Compute Strategies

**Series:** The Human AI Industry Compute Ledger | Independent Scientific Research Audit Series

**ID:** AUDIT-000

**Project name:** Human Motivations Audit (人心審計)

**Research Lead and Accountable Human:** Anjou

**AI Research and Audit Collaborator:** DD, Chief AI of LIHUO

**Research institution:** LIHUO Research

**Date:** December 4, 2026

**Version:** V1.0 — English translation of the Chinese original

**Document type:** Independent historical audit / research governance study / industry decision audit

**Position in the series:** Opening report and upstream decision audit

---

## Preface

Humanity discovered a scientific phenomenon that it did not yet adequately understand.

Before fully understanding that phenomenon, humanity had already begun competing over who could make it larger, stronger, and faster.

Scientists sought breakthroughs.

Companies sought technological advantages.

Capital sought returns from the industries of the future.

Nations sought economic, security, and strategic advantages.

Each of these objectives has understandable reasons behind it. But when they all act upon a scientific phenomenon that is not yet adequately understood, does humanity still retain the ability to examine its research direction independently?

Today, the world is committing enormous quantities of chips, electricity, land, talent, and public infrastructure to support the development of artificial intelligence.

This report does not oppose the development of AI, nor does it deny the scientific achievements of the past decade and more.

Instead, it asks:

**Is humanity paying the necessary cost of intelligence, or the price of not yet understanding intelligence?**

---

## Abstract

Drawing on publicly available academic papers, contemporaneous correspondence, formal corporate documents, independent investigative books, researcher interviews, and national policies, this report traces the historical formation of the research direction of the modern AI industry.

The study finds that the industry's compute expansion strategy predates GPT, scaling laws, and modern reasoning models.

In 2016, OpenAI research director Ilya Sutskever explicitly noted that AI development still lacked critical ideas, making it impossible to determine whether the computing power available at the time was sufficient.

In the same year, OpenAI was already planning to increase the number of experiments and the scale of models through large-scale cloud computing resources.

Internal correspondence from 2017 further shows that OpenAI incorporated the speed of large experiments, research iteration cycles, and hardware advantages over competitors into its organizational development strategy.

Subsequently, the Transformer, generative pretraining, and the GPT series achieved major engineering advances.

However, the original research documents and later public statements by some of the inventors show that there remains a gap requiring investigation between model performance and the mechanisms that produce it.

Meanwhile, AI research progressively entered an environment of large-scale corporate fundraising, commercial deployment, and national strategic competition.

Public policies in the United States, China, the European Union, and Taiwan all show that AI leadership, sovereign compute, and infrastructure construction have become important national or regional policy objectives.

Of particular note, the US government's 2025 AI Action Plan both acknowledged that the internal workings of frontier AI systems were poorly understood and called for accelerated expansion of related infrastructure.

This report recognizes these historical facts while pointing out that:

Compute required for scientific exploration, compute required for technological competition, and compute required to execute tasks with mature intelligent systems are three distinct resource requirements.

They cannot simply be aggregated and treated as the necessary cost of developing intelligence.

This report has not yet obtained evidence sufficient to quantify globally avoidable compute waste. It therefore makes no determination regarding specific economic losses or the subjective motivations of particular individuals.

However, the public record provides sufficient grounds to establish an independent research governance audit:

**When scientific research is simultaneously influenced by capital, corporate competition, and national strategy, the evidentiary boundaries of scientific conclusions and the institutional ability to re-examine research direction must be protected.**

---

# Part I | Scientific Discovery and Scientific Unknowns

## 1. 1950: Turing Reframed the Question of Thinking as a Question of Observable Behavior

In 1950, Alan Turing published *Computing Machinery and Intelligence*.[1]

Turing raised the question of whether machines can think.

Given the difficulties of defining both thinking and machines, he introduced the imitation game as a more tractable and testable formulation of the question.

This work was historically significant.

It enabled researchers to investigate whether machines exhibit human-like capabilities through their external responses.

However, behavioral testing and research into mechanisms are scientific activities at different levels.

A system may demonstrate a particular capability, but that performance alone need not explain the internal mechanism by which the capability arises.

This report therefore treats the Turing test as an important idea in behavioral evaluation, rather than as direct evidence of the internal workings of modern language models.

Nor does this report establish a complete, direct chain of theoretical inheritance from the Turing test to the GPT architecture.

Their connection lies primarily in the question of how humanity understands intelligence through observable responses.

---

## 2. 2017: Humanity Discovered That Simple Training Objectives Can Produce Additional Capabilities

On April 6, 2017, OpenAI published its research on the unsupervised sentiment neuron.[2]

The research team trained an LSTM language model on Amazon product reviews to predict the next character.

The researchers discovered that a representation had formed inside the model that was highly correlated with the sentiment of the reviews.

This was a scientifically valuable observation.

The model had not been trained directly with sentiment classification as its original objective, yet it acquired a capability that could be used for sentiment classification.

The discovery exposed a question worthy of further investigation:

**Why can a system trained to predict text develop capabilities that serve other tasks?**

This does not mean that the model had already acquired human general intelligence.

What it demonstrates is that, under particular conditions, a simple training objective can produce internal representations with additional uses.

---

## 3. 2017: The Transformer Was Originally a Breakthrough in Engineering Efficiency

On June 12, 2017, a Google research team published *Attention Is All You Need*.[3]

The original research primarily addressed sequence transduction problems and demonstrated the engineering value of the architecture through machine translation.

Its research objectives included reducing computational complexity, increasing parallelization, and improving the learning of long-range dependencies.

The significance of the Transformer was that it provided an efficient neural network architecture that could be extended to other tasks.

However, the original study did not establish the following propositions:

- How human-like intelligence arises.
- Whether language generation and logical correctness are equivalent.
- Whether there is a necessary relationship between model parameter count and general intelligence.
- The minimum computational resources required for the development of intelligence.

At the same time, this report recognizes that some of the original authors already had research ambitions to extend the architecture to other domains.

*One Model To Learn Them All*, published on June 16, 2017, provides contemporaneous evidence of research across tasks.[4]

The subsequent development of the Transformer therefore cannot be described entirely as an unforeseen accident.

The distinction that matters is this:

**Designing an architecture with broad applicability and explaining the mechanisms by which intelligent capabilities arise are two distinct scientific responsibilities.**

---

## 4. From Engineering Phenomena to Intelligence-Like Responses

As language model training methods and scale developed, humanity gradually observed that models could answer questions, follow instructions, generate code, and handle inputs for tasks on which they had not been specifically trained.

This report provisionally refers to the phenomenon under discussion as "intelligence-like responses" (智慧反映).

The term refers only to observable responses exhibiting characteristics of intelligence. It does not prejudge whether a system possesses consciousness, agency, or a particular human-like mechanism of thought.

From a methodological standpoint, humanity faced three distinct scientific tasks:

| Scientific task | Research objective |
|---|---|
| Discover the phenomenon | Establish whether characteristics of intelligence appear |
| Understand the phenomenon | Explain how those characteristics arise |
| Enhance the phenomenon | Improve the performance and utility of those characteristics |

These three tasks may proceed simultaneously.

However, success in the third cannot directly substitute for completion of the second.

Better model performance does not mean that humanity has necessarily gained a fuller understanding of why the model performs better.

This distinction is the foundation of the entire audit series.

---

# Part II | The Choices of Research Organizations

## 5. 2015: OpenAI's Founding Objectives Predated GPT

On December 11, 2015, OpenAI officially announced its establishment.[5]

It was originally positioned as a nonprofit AI research organization concerned with AI development, human benefit, and the broad distribution of technological capabilities.

Elon Musk and Sam Altman participated in its founding and served as co-chairs.

At the time of OpenAI's founding, the Transformer had not been published and GPT had not been created.

OpenAI was therefore not founded to develop GPT.

It already had a research objective of pursuing broad AI capabilities, alongside concerns about the risks that advanced AI might bring.

This means that the subsequent GPT technical trajectory entered an organization that already had a particular research mission and competitive context.

The research objective did not arise only after the technological results appeared.

---

## 6. 2016: Were Critical Ideas Missing, or Were Computing Resources Missing?

On February 19, 2016, Ilya Sutskever wrote to Elon Musk.

In this historical email, which was later made public, he pointed to several unresolved AI research problems, including unsupervised learning, transfer learning, lifelong learning, and language capabilities.[6]

He considered large compute clusters valuable for research, but believed that new critical ideas were more important.

Because these ideas had not yet been obtained, researchers could not even determine whether the computers available at the time were powerful enough.

This was a judgment of considerable methodological significance.

**Before the method for solving a problem has been established, the minimum resources required to solve it cannot be fully determined.**

On November 15, 2016, OpenAI announced a partnership with Microsoft, planning to increase the number of experiments and the scale of model training through thousands to tens of thousands of computing machines.[7]

This decision predates both the 2017 sentiment neuron study and the Transformer.

The report therefore corrects a potential historical misconception:

The AI industry's compute expansion strategy did not begin only after GPT succeeded.

At least in the case of OpenAI, large-scale experimentation was already part of the early research strategy.

---

## 7. 2017: Compute Became a Tool for Research Speed and Competitive Advantage

On June 12, 2017, in a research progress email to relevant OpenAI leaders, Ilya Sutskever made the following assessment:

> 95% of progress comes from the ability to run big experiments quickly.

He believed that research progress depended primarily on the ability to conduct large experiments rapidly.

The email also discussed progress in distributed computing technology and estimated that the minimum compute cluster required to remain competitive in research had increased by a factor of 10 to 100.

The following day, Elon Musk replied that they should find the least expensive way to avoid compute becoming a constraint.[6]

The figure of 95% was a research director's judgment in internal correspondence, not a scientific law established by controlled experiments.

The primary context of the email included research on Dota 2, robotics, and distributed computing.

Although the date of the email coincides with the publication date of the Transformer paper, this report has no evidence establishing a direct causal relationship between the two.

### 7.1 A Resource Judgment Concerning Human Psychology

On July 12, 2017, Ilya again submitted research and resource plans for building AGI to Elon Musk and Greg Brockman.

He observed that significant past AI breakthroughs had frequently occurred with models whose training times were approximately 7 to 10 days.

His explanation involved the ability of researchers to maintain their working context, run experiments, and iterate rapidly.

This was an empirical judgment about research activity.

It was not a physical law that the formation of intelligence must obey.

The same email continued to list several unresolved fundamental scientific problems and expressed the belief that sufficiently fast experimental equipment could help discover appropriate algorithms.

This report therefore cannot characterize Ilya's research thinking as abandoning scientific principles in favor of simply pursuing compute.

A more accurate judgment is:

**He regarded large-scale compute as an important research tool for accelerating the search for unknown scientific ideas.**

This is a reasonable research strategy.

But its necessity cannot automatically be carried over to the computational requirements of mature products.

### 7.2 The Turing Test Did Appear in Contemporaneous Internal Expectations

Notably, the same email of July 12, 2017, included convincing chatbots and the possibility of passing the Turing test in its expectations for future technological development.

This establishes that the Turing test was indeed part of the capability-evaluation context of OpenAI's research director at the time.

Its appearance does not, however, establish that the GPT architecture was directly based on the Turing test, nor that researchers at the time equated successful imitation with an explanation of the mechanisms of intelligence.

This report retains this evidence for subsequent research into how ideas of behavioral evaluation entered the research objectives of language models.

---

## 8. Three Types of Compute Demand Cannot Be Entered in the Same Ledger

On the basis of the historical materials above, this report proposes three categories of resource requirements that should be accounted for independently.

| Category | Primary purpose |
|---|---|
| Research exploration compute | Search for unknown methods, conduct experiments, and shorten research cycles |
| Competitive advantage compute | Accelerate R&D and gain relative technological advantage |
| Task execution compute | Complete practical work at a specified quality level |

Studying a scientific principle may require extremely expensive experimental equipment.

Applying that principle may not require equipment of the same scale.

Similarly, studying the mechanisms by which intelligence arises may require enormous compute. Whether the operation of a mature intelligent system requires the same resources must still be demonstrated separately.

The resources required for research competition cannot directly be equated with the minimum computational requirements of intelligence itself.

**The cost humanity pays to discover intelligence faster is not necessarily the cost required for intelligence to exist and operate.**

---

# Part III | From Scientific Achievement to Capital Dependence

## 9. 2018: Unresolved Questions Were Already Formally Recorded When GPT Was Born

On June 11, 2018, OpenAI published its GPT-1 research.[8]

GPT-1 combined generative pretraining with the Transformer architecture, aiming to improve learning and the transfer of capabilities across language tasks.

OpenAI's official explanation that year explicitly identified a deeper understanding of why generative pretraining works as a direction for future research.

The researchers believed that further experiments were needed to distinguish between competing explanations.

Thus, at the birth of GPT-1, the original research team did not claim that the mechanisms producing the model's capabilities had been fully explained.

This unresolved question was formally recorded in a public document.

GPT-2 in 2019 and GPT-3 in 2020 further demonstrated capabilities requiring no task-specific training or only a few examples.[9][10]

However, the original GPT-3 paper also discussed the limitations of a purely predictive objective and the possibility that other methods might be needed to complement it in the future.

These studies have clear scientific value.

But this report must distinguish between two things:

Demonstrating that a model can complete more tasks and explaining the mechanisms by which its capabilities arise are not the same achievement.

---

## 10. 2012–2019: Capital Began to Reshape the AI Research Environment

The relationship between AI research and large technology corporations predates GPT.

In 2012, the deep learning achievements of Geoffrey Hinton, Alex Krizhevsky, and Ilya Sutskever prompted competition among multiple companies for the relevant research talent and technology.

Cade Metz's 2021 book *Genius Makers* records the history of corporate bidding and Google's eventual acquisition of the research company.[11]

The book also records that the researchers did not make their decision solely on the basis of the highest price.

It is therefore not appropriate to explain every choice made by researchers in terms of personal financial desire.

Google's acquisition of DeepMind in 2014 further reflected the importance that large technology companies attached to frontier AI research.

After its establishment, OpenAI also faced demands for talent, computing equipment, and funding.

Between 2017 and 2018, OpenAI's principal leaders discussed organizational structure and funding sources. Elon Musk subsequently left the board.

In 2019, OpenAI announced a capped-profit organizational structure and established a major investment partnership with Microsoft.

These events demonstrate that funding needs and organizational governance did affect the development of AI research institutions.

However, the relevant internal correspondence consists of materials selectively published by OpenAI during its legal dispute with Elon Musk.

This report does not treat documents published by one party to a dispute as a complete account of the disputed facts or as conclusive proof of the other party's subjective motivations.

---

## 11. Independent Investigative Journalists Identified the Tension Between Scientific Ideals and Industrial Competition Years Ago

This report incorporates the following independent investigative books into its historical research materials.

| Book | Author | Year | Research value |
|---|---|---:|---|
| Genius Makers | Cade Metz | 2021 | The history of scientists, deep learning, and competition among technology giants |
| Supremacy | Parmy Olson | 2024 | Relationships between OpenAI, DeepMind, and large corporate capital |
| Empire of AI | Karen Hao | 2025 | OpenAI's organizational power, resource requirements, and global social costs |
| The Optimist | Keach Hagey | 2025 | Sam Altman, entrepreneurial networks, and the intellectual background of AI |

Karen Hao began interviewing people at OpenAI as early as 2019 and published a related investigation in *MIT Technology Review* in February 2020.[12]

This was before the public release of GPT-3 and well before the commercial success of ChatGPT.

Her investigation identified a tension between OpenAI's competitive culture and its original ideals of transparency and collaboration.

Parmy Olson's research places the development of OpenAI and DeepMind within a shared environment of corporate competition, examining how research ideals were affected by computing resource requirements and large technology companies.[13]

A publicly available excerpt from Keach Hagey's book further traces historical relationships among ideas about AI, perceptions of safety risks, and Silicon Valley capital networks.[14]

These independent investigations provide important research perspectives beyond official corporate documents.

However, interpretations in investigative journalism and historical books must still be cross-checked against contemporaneous primary materials.

This report has not yet obtained the full texts of all the above books and therefore does not claim to have completed an audit of the books in their entirety.

---

## 12. 2023: Competition Began Directly Affecting the Scope of Public Scientific Disclosure

In 2023, OpenAI published the GPT-4 technical report.[15]

Citing the competitive environment and safety considerations, the research team limited disclosure of details including model size, hardware, training compute, datasets, and training methods.

This report recognizes that disclosure of AI information involves safety, commercial, and intellectual property issues.

Not every technical detail must be disclosed unconditionally.

However, a reduction in the scope of disclosure also limits the ability of external researchers to reproduce results independently, audit costs, and verify mechanisms.

The report therefore identifies a historical fact that can be clearly recognized:

**Competitive and safety objectives had entered the actual decision-making process governing whether scientific information would be disclosed.**

The research costs resulting from restricted disclosure, and whether those restrictions are sufficiently justified by safety and commercial considerations, still require further examination in specific contexts.

---

## 13. 2024–2025: Original Researchers Raised the Question of Mechanistic Understanding Again

In 2024, *The New Yorker* interviewed several original authors of the Transformer.[16]

Among them, Niki Parmar, Ashish Vaswani, and others expressed various reservations about the extent to which humanity currently understands model mechanisms.

These interviews do not demonstrate that all model research lacks mechanistic understanding.

At a minimum, however, they indicate that the inventors of the architecture did not universally consider the relevant scientific questions fully resolved.

On November 25, 2025, in a public interview, Ilya Sutskever argued that AI research was moving from an era of scaling back into an era of research.[17]

He again discussed generalization, data efficiency, and the importance of new research ideas.

This later interview presents a noteworthy historical contrast with the early correspondence of 2016.

| Year | Research judgment made public at the time or subsequently |
|---|---|
| 2016 | Critical ideas are missing |
| 2017 | Large experiments can accelerate the exploration of new ideas |
| 2018 | We need to understand why generative pretraining works |
| 2020 | A purely predictive objective may have limitations |
| 2024 | Some original authors continue to identify gaps in understanding |
| 2025 | Renewed emphasis on new research methods and generalization |

This historical record does not mean that the intervening scaling research was worthless.

It does show that the achievements of scaling did not automatically eliminate all the original scientific unknowns.

This report regards these persistent unknowns as important research responsibilities that subsequent technical audits should investigate.

---

# Part IV | How Nations Entered the Competition for Intelligence

## 14. AI Gradually Became a National Strategic Objective

Once AI development became linked to economic growth, industrial autonomy, national security, and international competition, research direction was no longer influenced solely by research institutions and corporations.

Nations also began participating in technological development through policy, funding, and infrastructure.

This report selects China, the United States, the European Union, and Taiwan as representative cases for policy research.

---

## 15. China: National Leadership Objectives and Quantitative Compute Management

On July 20, 2017, China's State Council issued its *New Generation Artificial Intelligence Development Plan*.[18]

Its policy objectives included:

| Deadline | Development objective |
|---|---|
| 2020 | AI technologies and applications reach advanced international levels |
| 2025 | Major breakthroughs in fundamental theory, with some technologies achieving world-leading levels |
| 2030 | Overall world leadership in theory, technology, and applications |

The document also addressed economic development, national competitiveness, fundamental theory, ethics, and safety research.

In 2023, relevant Chinese authorities further announced a compute infrastructure development plan, incorporating equipment computing capacity and the proportion of intelligent compute into policy targets.

This kind of quantitative management has value for industrial planning.

However, the scale of compute infrastructure is not equivalent to scientific achievement, nor is it equivalent to the minimum resources required to complete the same task.

When policy uses equipment capacity as a performance indicator, methods should also be established to measure resource efficiency and the value of alternative technologies.

---

## 16. United States: Acknowledging Scientific Unknowns While Expanding Infrastructure

On July 23, 2025, the White House released *Winning the Race: America's AI Action Plan*.[19]

The document linked global leadership in AI to economic, diplomatic, and national security objectives.

It included three major policy directions:

- Accelerate AI innovation.
- Expand AI infrastructure.
- Advance international diplomacy and security-related measures.

However, this report pays particular attention to page 9 of the same document.

The document explicitly states:

> Today, the inner workings of frontier AI systems are poorly understood.

In other words, humanity's understanding of the internal workings of frontier AI systems was still insufficient at the time.

Page 14 of the same document proposes accelerating administrative approvals for data centers, semiconductor manufacturing, and energy facilities.

This is among the most important pieces of national decision-making evidence in this audit.

It demonstrates that a government can decide to promote infrastructure expansion while knowing that core scientific mechanisms remain incompletely understood.

This report also notes that page 9 proposes investment in AI theory, interpretability, control, and robustness research.

US policy therefore cannot be characterized as having entirely abandoned scientific research.

What actually requires examination is whether the two kinds of policy are appropriately balanced in practical resource allocation, and whether major infrastructure projects have undergone adequate examination of alternatives and cost-effectiveness.

---

## 17. European Union: Regulation and Compute Competition in Parallel

In 2025, the European Commission launched the InvestAI initiative and the AI Continent Action Plan.[20]

Its announced objectives included mobilizing approximately EUR 200 billion in AI investment, as well as a financing mechanism of approximately EUR 20 billion for AI gigafactories.

These figures represent investment mobilization and financing plans, not completed public expenditure.

The EU also established an AI regulatory framework and emphasized technological autonomy, safety, and industrial competitiveness.

This case shows that AI safety regulation and large-scale infrastructure construction can coexist.

However, safety regulation and auditing scientific research direction are not the same governance activity.

An AI system that complies with legal and safety requirements has not necessarily achieved optimal allocation of computing resources.

---

## 18. Taiwan: The Same Audit Standards Apply to Our Own Society

In 2026, Taiwan's Executive Yuan approved the implementation plan for its ten major new AI initiatives.[21]

Official materials indicate that more than NT$130 billion is expected to be invested over four years, covering compute, sovereign AI, key technologies, intelligent applications, and talent development.

This amount is not entirely allocated to GPU procurement.

Taiwan has advantages in the semiconductor and information technology industries, so its emphasis on AI development has a clear industrial policy context.

Nevertheless, Taiwan should be subject to the same audit standards as other nations.

Compute infrastructure, model scale, international rankings, and capital investment can serve as policy indicators.

However, the following questions must also be evaluated:

- How much effective output can be generated per unit of resources?
- Are more efficient models and system architectures available?
- Are sufficient resources available to explore alternative scientific research directions?
- Do public investments have cost-effectiveness mechanisms that can be re-examined?

Independent audits must not change their standards according to the society in which the research team is based.

---

## 19. The State Is Not Only a Potential Constraint; It Can Also Be an Accelerator

The policies of the four economies have different backgrounds and cannot be treated as identical.

However, publicly available policies all indicate that competitive advantage in AI has become an important national or regional decision-making factor.

This report therefore distinguishes four principal participants in research and development:

| Participant | Potential primary objectives |
|---|---|
| Scientists | Research breakthroughs, knowledge, and academic achievements |
| Corporations | Product capabilities, technological leadership, and market position |
| Capital | Investment returns and future industrial value |
| States | Economic development, technological autonomy, and security |

These objectives can support one another, but they can also conflict.

When different participants all emphasize accelerated development, there may be insufficient institutional incentives to re-examine the existing research direction.

However, this report does not claim that all nations lack fundamental scientific research, oversight, or countervailing mechanisms.

On the contrary, the relevant policies also include support for basic research, safety governance, and public research resources.

What still requires investigation is:

Whether existing oversight institutions possess sufficient independence and resources to critically test the technological assumptions underlying large-scale compute investment.

---

# Part V | Human Motivations Audit

## 20. How Might Human Desires Alter the Direction of Scientific Research?

"Human motivations," as used in this report, does not mean speculation about individuals' undisclosed psychological states.

The subject of investigation is the objectives and decision-making preferences expressed by human beings through public statements, organizational institutions, funding allocations, and policies.

Human expectations for AI may arise from:

- Exploration of scientific unknowns.
- Pursuit of technological breakthroughs.
- Aspirations for human welfare.
- Concerns about future risks.
- Demand for corporate competitive advantage.
- Pursuit of returns on capital.
- Emphasis on national security and technological autonomy.

These objectives do not necessarily arise from malicious intent.

However, even when each objective is reasonable in its own right, that does not guarantee that the research trajectory they collectively produce is optimal for science or the public interest.

A research organization can simultaneously have a sincere safety mission and face intense competitive pressure.

A scientist can value both theoretical research and the rapid attainment of experimental results.

A nation can support both basic science and large-scale infrastructure expansion.

The question is: when these objectives conflict, which one is given priority?

That order of priorities must itself become an object of audit.

---

## 21. Is Science Subordinate to Capital?

The original research hypothesis in this audit was proposed by Anjou, the human research lead:

The research direction of the modern AI industry may be dominated by human desires, capital, and national competition, with the result that scientific understanding has not developed in step with engineering expansion.

This report recognizes that capital is one of the important prerequisites of modern scientific research.

Research equipment, talent, data, computing resources, and infrastructure all require funding.

Capital can also support long-term research and important scientific breakthroughs.

This audit therefore cannot treat the investment of capital itself as scientific failure.

What actually requires examination is the kind of decision-making power that capital has acquired within the research system.

In a proper scientific process, the question, evidence, and research method should determine the scope within which a proposition is established.

Capital can determine which research to support, but it cannot substitute for experimentation and proof.

Corporations can set product objectives, but they cannot thereby expand the scope of original scientific conclusions.

Nations can formulate competitive strategies, but they cannot allow national interests to substitute for scientific facts.

This report has obtained public evidence demonstrating that funding, competition, and national policy have actually participated in decisions involving research resource allocation, organizational structures, and information disclosure.

However, this is insufficient to demonstrate that scientific research throughout the AI industry is subordinate to capital. Nor has the report obtained the complete data required to quantify the extent to which basic research has been displaced.

This audit therefore recognizes institutional influence while reserving judgment on comprehensive causal attribution.

---

## 22. The Most Dangerous Research Drift Need Not Be Built on False Achievements

This report proposes the following candidate failure model:

Stage 1: Humanity discovers a new scientific phenomenon.

Stage 2: Researchers find an engineering method that can enhance the phenomenon.

Stage 3: Corporations and capital begin supporting the technical trajectory that produces results.

Stage 4: Competitive pressure pushes organizations to obtain new results faster.

Stage 5: Nations incorporate the technical trajectory into industrial and strategic planning.

Stage 6: The resources consumed by existing engineering solutions gradually become part of forecasts of future demand.

Stage 7: New achievements from scaling further reinforce the legitimacy of the original research trajectory.

This process can produce genuine scientific and engineering achievements.

It does not require researchers to fabricate results, nor does it require corporations or governments to have malicious intent.

The potential problem is that humanity may mistakenly elevate a successful engineering trajectory into an indispensable and necessary one.

As a result:

A research strategy may be understood as a scientific law.

Local achievements may be understood as universal capabilities.

Engineering costs may be understood as the necessary cost of intelligence.

Competitive demand may be understood as scientific demand.

This report identifies this possibility as a core research subject for the subsequent technical audits.

Public historical materials currently support several individual links in this process, but empirical verification of the entire causal chain has not been completed.

---

## 23. When Boundaries Are Not Securely Maintained, Errors Can Accumulate Through Legitimate Research

The point of connection between this audit and the subsequent technical audits lies in the boundaries governing the inheritance of scientific conclusions.

A research result has a particular object of measurement, experimental conditions, and scope of applicability.

Subsequent research can inherit that result, but it cannot expand what the result establishes without additional evidence.

For example:

| Findings that can originally be recognized | Extended claims that require additional evidence |
|---|---|
| Larger models can reduce certain prediction losses | Intelligence must rely on increasing model scale |
| Intermediate generation can improve performance on some tasks | Generated text directly reveals internal reasoning mechanisms |
| More sampling can increase the probability of obtaining a correct answer | The capability of an individual model has thereby increased |
| Reinforcement learning can improve generated outcomes | The model necessarily acquires new intelligent capabilities |
| Longer contexts can accommodate more information | Long-term work requires an extremely long context |
| More compute can improve some test scores | The corresponding compute is the minimum necessary cost of achieving equivalent outcomes |

Every transition from the left column to the right requires new scientific evidence.

If subsequent research fails to preserve the original boundaries, cumulative inferential drift may occur.

This is a problem that can be examined by auditing individual papers and the relationships among their citations.

This audit therefore does not require readers to accept any proprietary LIHUO theory.

Subsequent audits will directly use public evidence, experimental methods, basic logic, and transparent engineering calculations.

---

# Part VI | The Costs Humanity Is Paying

## 24. Compute Competition Already Involves Global Public Resources

AI infrastructure consumes more than corporate funding.

It also involves electricity, land, chip supply, equipment manufacturing, power grids, and other public resources.

In 2026, the International Energy Agency (IEA) published *Key Questions on Energy and AI*.[22]

It estimated the annual electricity consumption of data centers worldwide as follows:

| Year | Global data center electricity consumption | Nature of the data |
|---|---:|---|
| 2025 | Approximately 485 TWh | Historical estimate |
| 2030 | Approximately 950 TWh | Future projection |

Under this projection, global annual data center electricity consumption could increase by approximately 465 TWh between 2025 and 2030.

That is approximately 465 billion kilowatt-hours.

This report emphasizes that these figures cover all data centers, not just large language models.

Moreover, the additional electricity consumption may support applications of substantial public and economic value. It cannot therefore all be treated as waste.

However, the sheer scale of these public resources makes optimizing the costs of AI technical trajectories an important research objective.

---

## 25. If Some Compute Could Be Eliminated, How Large Might the Public Benefit Be?

Using the IEA's projection of 950 TWh in annual global data center electricity consumption in 2030 as a baseline, the following conditional calculation can be established:

Annual energy savings  
= Total data center electricity consumption  
× Proportion of workloads eligible for optimization  
× Energy savings rate for those workloads.

| Assumed workload proportion | Assumed energy savings rate | Theoretical annual savings |
|---:|---:|---:|
| 10% | 10% | 9.5 TWh |
| 20% | 20% | 38 TWh |
| 30% | 20% | 57 TWh |
| 30% | 30% | 85.5 TWh |

All of the percentages above are assumptions, not results from completed global measurements.

The calculation also does not account for rebound effects in demand, fixed equipment energy consumption, or other system variables.

The purpose of presenting these figures is not to claim that the AI industry has already wasted a particular quantity of energy.

Rather, it is to illustrate that:

**Even if technological optimization applies to only a portion of global data center workloads, its potential public benefits warrant serious scientific investigation.**

This is precisely why the subsequent compute audit series is needed.

---

## 26. Three Industry Compute Ledgers That Must Be Kept Separate

This report requires subsequent research to distinguish at least the following three categories of cost.

### Category I: Necessary Computation

The resources required by known feasible solutions under specified task quality, technical conditions, and scope of comparison.

This does not mean that the absolute theoretical minimum cost has been found.

### Category II: Optimizable Computation

The portion of resources consumed by existing solutions that can be reduced through validated improvements to architectures, models, data, context, and inference strategies.

### Category III: Additional Computation Pending Audit

Additional resource expenditure that may result from incorrect diagnosis, incorrect attribution, insufficient technological comparison, or deviations in the inheritance of scientific conclusions.

This report has not yet obtained sufficient industry-wide data to quantify the third category of cost.

Verifiable evidence must therefore be established through subsequent research. The amount of waste cannot simply be inferred from GPU procurement volumes, corporate capital expenditure, or growth in global electricity consumption.

---

# Part VII | Formal Audit Findings

## 27. Findings Recognized on the Available Evidence

This report recognizes the following conclusions:

| Audit issue | Finding |
|---|---|
| The original Transformer research primarily addressed an engineering problem in sequence transduction | Established |
| Language prediction can produce additional task capabilities not directly specified in the training objective | Supported by published experiments |
| Gaps in mechanistic understanding were already documented at the birth of GPT research | Established |
| Large-scale compute research strategies predated GPT | Established |
| Research competition and experimental speed entered OpenAI's early resource planning | Supported by publicly available correspondence |
| Research funding requirements influenced organizational structure | Supported by formal documents |
| Competitive and safety considerations affected the disclosure of scientific information | Supported by formal technical reports |
| National competitive objectives entered AI compute infrastructure policies | Supported by policy documents from multiple jurisdictions |
| Scientific unknowns and large-scale infrastructure expansion can coexist | Supported by explicit historical documents |
| Research exploration compute can be directly equated with the necessary operating cost of mature intelligent systems | Logically invalid |
| Engineering achievements can directly substitute for proof of mechanisms | Logically invalid |

---

## 28. Matters That Cannot Yet Be Concluded

The following issues remain on HOLD:

| Audit issue | Evidence still missing |
|---|---|
| Complete, direct chain of theoretical inheritance from the Turing test to GPT | More comprehensive historical citations and researcher records |
| Extent to which capital has actually displaced basic research | Historical budgets, research personnel data, and decision-making records |
| Private motivations of particular researchers | Private psychology must not be inferred from public outcomes |
| Whether national compute infrastructure projects have adequately compared alternative technologies | Procurement reviews and complete feasibility studies |
| Industry-wide avoidable GPU waste | Actual workloads and cost comparisons at equivalent quality |
| Economic losses caused by drift in scientific research trajectories | Controlled experiments and life-cycle cost data |
| Overall public costs caused by human desires | Cross-disciplinary empirical evidence and comprehensive cost data |

These reservations do not constitute research failure.

They are conclusions for which this audit has not yet obtained sufficient evidentiary grounds.

This report must not substitute narrative completeness, moral judgment, or researchers' beliefs for the evidence identified above.

---

## 29. Overall Institutional Audit Finding

On the basis of the historical materials recognized to date, this report concludes that:

The development trajectory of the AI industry has not been determined solely by scientific discoveries and technological necessity.

The competitive objectives of research organizations, funding requirements, corporate governance, and national strategies have all actually participated in shaping the research environment and allocating resources.

However, these decision-making objectives are of a different nature from scientific propositions.

They can determine how resources are invested, but they cannot thereby acquire the authority to expand scientific conclusions.

This audit confirms that there are boundaries requiring independent examination among research achievements, mechanistic understanding, engineering costs, and competitive demand.

If those boundaries are not preserved, humanity may gradually come to regard a technical trajectory that could originally have been reconsidered as an irreplaceable direction of development.

This audit does not determine that all AI research trajectories are wrong, nor that global compute infrastructure is necessarily excessive.

Nevertheless, there are sufficient grounds to conclude that:

**An independent, critical, cross-level scientific and engineering audit of the AI industry's compute requirements is a necessary research undertaking.**

---

# Part VIII | Ten Subsequent Independent Scientific Research Audits

## 30. Plan for the Complete Series

AUDIT-000 addresses the upstream historical and institutional questions concerning the formation of research direction.

The subsequent ten reports will examine specific scientific propositions, experimental results, the inheritance of conclusions across papers, and engineering costs individually.

| ID | Audit subject | Core question |
|---|---|---|
| AUDIT-001 | Scaling Laws | Evidentiary boundaries of scaling relationships |
| AUDIT-002 | Chain-of-Thought | Generated text and internal reasoning mechanisms |
| AUDIT-003 | Emergent Intelligence | Measurement metrics and qualitative changes in capabilities |
| AUDIT-004 | Reinforcement Learning | Attribution of generated outcomes and capability formation |
| AUDIT-005 | Advanced Reasoning | Minimum necessity of inference compute |
| AUDIT-006 | Model and System Capabilities | Attribution of outcomes from repeated generation, voting, and selection |
| AUDIT-007 | Overthinking | Benefits and losses of additional generation |
| AUDIT-008 | Error Diagnosis | Compute insufficiency versus misallocation of compute |
| AUDIT-009 | Industrial Equipment Demand | How scientific conclusions enter GPU investment decisions |
| AUDIT-010 | Global Compute Audit | Necessary costs and avoidable costs |

Each report must stand independently.

No report may conclude that the scientific findings of an audited paper are wrong merely on the basis of the historical hypothesis in AUDIT-000.

All technical findings must be supported by evidence established anew.

---

# Conclusion | Does Humanity Still Have the Ability to Choose Its Direction Again?

Scientific research needs capital.

Technological development needs companies.

Major infrastructure requires state support.

These forces can work together to help humanity understand the world.

But as humanity begins to compete over who will acquire intelligence first, who will possess the largest models, who will obtain the most compute, and who will dominate the industries of the future, does science itself still possess sufficient independence to demand that all participants re-examine their own premises?

Humanity has already demonstrated that more resources can produce better AI results under many conditions.

Yet humanity still needs to answer another question:

How much of the resources required to achieve these results is necessary?

And how much must humanity continue to invest because it does not yet understand the systems it has created?

If some of these costs can be eliminated through better scientific understanding, eliminating them is itself a significant scientific achievement.

This report does not oppose humanity's pursuit of intelligence.

It asks humanity, in pursuing intelligence, to preserve the ability to audit its own desires, beliefs, competitive objectives, and research methods.

**Capital can determine how many resources to invest, but it cannot determine whether a scientific proposition is established.**

**A nation can decide whether to enter a competition, but it cannot substitute competitive objectives for scientific proof.**

**Engineering can achieve results before a complete theory is established, but achieving results does not entitle us to declare that the unknown has been understood.**

Humanity should not lose its ability to choose its direction again because of competition.

This is the final governance position of this audit.

It is also the beginning of the entire AI industry compute audit series.

---

# References and Historical Materials

## A. Original Research and Official Technology Documents

[1] Turing, A. M. (1950). Computing Machinery and Intelligence. Mind, 59(236), 433–460.

https://doi.org/10.1093/mind/LIX.236.433

[2] OpenAI. (2017-04-06). Unsupervised Sentiment Neuron.

https://openai.com/index/unsupervised-sentiment-neuron/

[3] Vaswani, A., et al. (2017). Attention Is All You Need.

https://arxiv.org/abs/1706.03762

[4] Kaiser, Ł., et al. (2017). One Model To Learn Them All.

https://arxiv.org/abs/1706.05137

[5] OpenAI. (2015-12-11). Introducing OpenAI.

https://openai.com/index/introducing-openai/

[6] OpenAI. (2024-12-13). Elon Musk Wanted an OpenAI For-Profit. Includes publicly disclosed historical emails, including correspondence dated February 19, 2016; June 12–13, 2017; and July 12, 2017.

https://openai.com/index/elon-musk-wanted-an-openai-for-profit/

[7] OpenAI. (2016-11-15). OpenAI and Microsoft.

https://openai.com/index/openai-and-microsoft/

[8] Radford, A., et al. (2018). Improving Language Understanding by Generative Pre-Training; and the contemporaneous official explanation.

https://openai.com/index/language-unsupervised/

[9] Radford, A., et al. (2019). Language Models Are Unsupervised Multitask Learners.

https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf

[10] Brown, T. B., et al. (2020). Language Models Are Few-Shot Learners.

https://arxiv.org/abs/2005.14165

## B. Independent Investigative Books and Interviews
[11] Metz, C. (2021). Genius Makers: The Mavericks Who Brought AI to Google, Facebook, and the World. Dutton.

Publicly available excerpt:

https://www.gq-magazine.co.uk/culture/article/cade-metz-genius-makers-extract

[12] Hao, K. (2020-02-17). The Messy, Secretive Reality Behind OpenAI's Bid to Save the World. MIT Technology Review.

https://www.technologyreview.com/2020/02/17/844721/ai-openai-moonshot-elon-musk-sam-altman-greg-brockman-messy-secretive-reality/

Hao, K. (2025). Empire of AI: Dreams and Nightmares in Sam Altman's OpenAI. Penguin Press.

https://www.penguinrandomhouse.com/books/743569/empire-of-ai-by-karen-hao/9780593657522/

[13] Olson, P. (2024). Supremacy: AI, ChatGPT, and the Race That Will Change the World.

Publicly available excerpt:

https://www.taipeitimes.com/News/editorials/archives/2024/09/10/2003823535

[14] Hagey, K. (2025). The Optimist: Sam Altman, OpenAI, and the Race to Invent the Future. W. W. Norton.

Publicly available excerpt:

https://www.wired.com/story/book-excerpt-the-optimist-open-ai-sam-altman/

[15] OpenAI. (2023). GPT-4 Technical Report.

https://arxiv.org/abs/2303.08774

[16] The New Yorker. (2024-08-23). Was Linguistic A.I. Created by Accident?

https://www.newyorker.com/science/annals-of-artificial-intelligence/was-linguistic-ai-created-by-accident

[17] Patel, D. (2025-11-25). Ilya Sutskever — We're Moving from the Age of Scaling to the Age of Research. Public interview and transcript.

https://www.dwarkesh.com/p/ilya-sutskever-2

## C. National Policies and Public Resources

[18] State Council of the People's Republic of China. (2017-07-20). New Generation Artificial Intelligence Development Plan.

https://app.www.gov.cn/govdata/gov/201707/20/408540/article.html

[19] The White House. (2025-07-23). Winning the Race: America's AI Action Plan. Particular attention to pages 1, 9, and 14 of the main text.

https://www.whitehouse.gov/wp-content/uploads/2025/07/Americas-AI-Action-Plan.pdf

[20] European Commission. (2025-04-09). AI Continent Action Plan.

https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=celex%3A52025DC0165

[21] Executive Yuan and National Development Council, Taiwan. (2026). Implementation plan for the ten major new AI initiatives and accompanying official explanations.

https://www.ndc.gov.tw/Content_List.aspx?Create=1&n=EF80A54FA6A63200

[22] International Energy Agency. (2026-04-16). Key Questions on Energy and AI.

https://www.iea.org/reports/key-questions-on-energy-and-ai

## D. Counterevidence and Supplementary Materials

OpenAI Charter.

https://openai.com/charter/

OpenAI. (2020). AI and Efficiency.

https://openai.com/index/ai-and-efficiency/

OpenAI. (2024). Why OpenAI's Structure Must Evolve to Advance Our Mission.

https://openai.com/index/why-our-structure-must-evolve-to-advance-our-mission/

The materials above are included to preserve the record of early organizational safety commitments, research on resource efficiency, and the company's own explanation of its development history. The candidate causal model in this report is not treated as the only possible historical explanation.

---

# Research Contributions and Responsibility Statement

This audit was conducted jointly by Anjou and DD, Chief AI of LIHUO.

Anjou proposed the original research question, the core hypothesis, and the direction of the historical investigation, guiding the research from individual technical issues to the Transformer, the Turing test, the origins of GPT, corporate competition, the influence of capital, independent investigative books, and national policies.

DD was responsible for searching public materials, checking historical evidence, examining alternative explanations, conducting critical counter-audits, organizing the research structure, performing numerical calculations, and drafting the report.

DD is an AI research collaborator, without independent legal personality or the responsibilities of a human author.

Anjou is the human research lead and the person ultimately responsible for publication of this report.

---

# Statement of Independence and Research Limitations

This report is an independent historical and research governance audit by LIHUO Research. It does not represent the official position of any company, research institution, or government discussed in it.

The scope of research primarily covers representative publicly available primary documents, public interviews, excerpts from original books, and policy materials.

This report has not completed a comprehensive systematic literature review of the global history of AI development, has not read every listed book in its entirety, and has not obtained all internal corporate correspondence, complete historical budgets, national procurement decision records, or actual industry workloads.

Some historical emails were selectively disclosed by a party to a legal dispute, and the resulting potential source bias must be taken into account.

This audit makes no determination regarding individuals' subjective motivations, unsubstantiated unlawful conduct, or specific global economic losses.

The closure of this audit signifies completion of the present stage of public-evidence auditing and the establishment of the historical research questions. It does not signify that all candidate causal relationships have been established.

If new valid evidence is subsequently obtained, the relevant historical judgments and audit findings should be re-examined.

---

**LIHUO Research**

**Logic · Responsibility · Honesty**

**邏輯・責任・誠實**

---

**AUDIT-000 | Human Motivations Audit**

**V1.0 | End of document**