import joblib
import traceback

try:
    model = joblib.load('modelo_arvore_decisao.pkl')
    print("Model loaded with joblib.")
    print(type(model))
    print("DIR of model:", dir(model))
    if hasattr(model, "feature_names_in_"):
        print("Expected features (feature_names_in_):", model.feature_names_in_)
    elif hasattr(model, "feature_names_"):
        print("Expected features (feature_names_):", model.feature_names_)
    else:
        print("No predefined feature names found.")

except Exception as e:
    print("Joblib load failed.")
    traceback.print_exc()
