

The proposed Integrated Medicine Recommender and Price Evaluation System: MedCompare is a web-based healthcare application that allows users to search medicines directly by name and retrieve structured details such as brand, composition, and price. The system performs dataset filtering using Pandas and applies price-based sorting to identify the most affordable option. The backend is implemented using Flask with dynamic result rendering through Jinja2 templates.

For disease-based queries, the system retrieves relevant allopathic medicines and ayurvedic remedies from structured datasets. It performs keyword-based filtering to generate medicine suggestions, while also providing price comparison for allopathic medicines. This integrated approach enables users to compare conventional and natural treatment options within a single platform.

The system also supports printed prescription image upload using Gemini API. Extracted text undergoes normalization and is processed using a hybrid matching engine that combines exact lookup and RapidFuzz-based similarity scoring. Confidence-based filtering ensures reliable medicine identification from prescription images.
