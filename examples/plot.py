"""Generate a vector plot from synthetic loss values."""

import alethic_plot as ap


def main():
    fig, ax = ap.subplots(width="single")
    epochs = [1, 2, 3, 4]
    ax.plot(epochs, [1.2, 0.85, 0.62, 0.45], label="SGD", **ap.series("sgd"))
    ax.plot(epochs, [1.1, 0.71, 0.46, 0.34], label="Adam", **ap.series("adam"))
    ax.set(xlabel="Epoch", ylabel="Training loss", xticks=epochs)
    ax.legend()
    for path in ap.save(fig, "dist/example-plot", strict=True):
        print(path)


if __name__ == "__main__":
    main()
