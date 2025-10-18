import os
import torch

class ModelLoader:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None

    def load_model(self):
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model file not found: {self.model_path}")
        
        self.model = torch.load(self.model_path)
        self.model.eval()  # Set the model to evaluation mode

    def infer(self, input_tensor):
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")
        
        with torch.no_grad():
            output_tensor = self.model(input_tensor)
        return output_tensor

    def get_model(self):
        return self.model