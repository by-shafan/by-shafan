# Shafan Z

**Applied AI · Python** &nbsp; / &nbsp; [Portfolio](https://my-portfolio-six-beta-30.vercel.app/)

I build tools that let people check what a model found. In DEFECTRA AI, that means comparing a heatmap with the original photo. In ScholarRAG, it means jumping from an answer to the passage that supports it.

## [DEFECTRA AI](https://github.com/by-shafan/defectra-ai) · Visual inspection

Can you spot the damage on the bottle rim? Drag the divider in the app to see where the model flagged a defect. The inspection station runs locally and saves each review in SQLite.

[![DEFECTRA AI comparison view showing a damaged bottle rim and its anomaly heatmap](https://raw.githubusercontent.com/by-shafan/defectra-ai/main/docs/screenshots/compare.png)](https://github.com/by-shafan/defectra-ai/blob/main/docs/DEMO.md)

[Try the walkthrough](https://github.com/by-shafan/defectra-ai/blob/main/docs/DEMO.md) &nbsp; · &nbsp; [How the detector works](https://github.com/by-shafan/defectra-ai/blob/main/docs/MODEL.md)

## More projects

| Project | What you can explore |
| --- | --- |
| [ScholarRAG](https://github.com/by-shafan/scholar-rag) | Search textbooks and lecture transcripts. Inspect the passages retrieved for a question before asking a language model to answer. |
| [CollectIQ](https://github.com/by-shafan/CollectIQ) | See how a desktop app uses payment forecasts to help a collections team prioritize follow-ups. |
| [Fraud detection](https://github.com/by-shafan/fraud_detection) | Compare three classifiers on imbalanced transactions. Only the training data is resampled, so evaluation reflects the original class balance. |

I use **PyTorch** and **scikit-learn** for modeling, **Streamlit** and **PySide6** for interfaces, and **SQLite** for local storage.
