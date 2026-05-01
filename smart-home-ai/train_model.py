# train_model.py
import numpy as np
import pandas as pd
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping

def create_synthetic_dataset(n=5000):
    rng = np.random.RandomState(42)
    temperature = rng.uniform(15, 35, size=n)
    hour = rng.randint(0, 24, size=n)
    occupancy = rng.choice([0, 1], size=n, p=[0.4, 0.6])

    base_usage = (
        20
        + (temperature - 15) * 9
        + occupancy * 50
        + np.maximum(0, 10 - np.abs(hour - 19)) * 15
    )
    energy_usage = base_usage + rng.normal(0, 25, size=n)

    df = pd.DataFrame({
        "temperature": temperature,
        "hour": hour,
        "occupancy": occupancy,
        "energy_usage": energy_usage
    })
    return df

def train_and_save_model(output_path="energy_model.h5"):
    print("[INFO] Creating synthetic dataset...")
    df = create_synthetic_dataset(5000)
    
    X = df[["temperature", "hour", "occupancy"]].values
    y = df["energy_usage"].values

    # normalize inputs
    X[:, 0] = (X[:, 0] - 20) / 10
    X[:, 1] = X[:, 1] / 23

    print("[INFO] Building model...")
    model = Sequential([
        Dense(32, activation="relu", input_shape=(3,)),
        Dense(16, activation="relu"),
        Dense(8, activation="relu"),
        Dense(1)
    ])

    # ✅ NO metrics (works on Keras 3)
    model.compile(optimizer=Adam(0.001), loss="mse")

    print("[INFO] Training model...")
    es = EarlyStopping(monitor="loss", patience=5, restore_best_weights=True)

    model.fit(X, y, epochs=40, batch_size=64, verbose=1, callbacks=[es])

    print(f"[INFO] Saving model to {output_path} ...")
    model.save(output_path)

    print("[SUCCESS] Model training complete!")

if __name__ == "__main__":
    train_and_save_model()

