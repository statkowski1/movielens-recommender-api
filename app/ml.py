import implicit
import joblib
from scipy.sparse import load_npz
from app.config import settings

def load_model():
    model = implicit.cpu.als.AlternatingLeastSquares.load(settings.model_path)
    mappings = joblib.load(settings.mapping_path)
    train_matrix_csr = load_npz(settings.train_matrix_csr_path)

    return model, mappings, train_matrix_csr
