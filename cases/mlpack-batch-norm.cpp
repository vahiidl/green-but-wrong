// Fix: https://github.com/mlpack/mlpack/pull/2999
// mlpack affected: 0d9de4b5 | repaired: 7cf46880
// Wrong value: 0 instead of 3 after a binary reload.
// (set -eo pipefail; mkdir -p inc; curl -fsSL "https://codeload.github.com/mlpack/mlpack/tar.gz/0d9de4b541de12413dcd77d184390a3a59b2cb59" | tar -C inc -xz --strip-components=2 --wildcards '*/src/mlpack'; touch inc/mlpack/{mlpack_export.hpp,core/util/arma_config.hpp}; curl -fsSL https://codeload.github.com/USCiLab/cereal/tar.gz/refs/tags/v1.3.0 | tar -C inc -xz --strip-components=2 --wildcards '*/include/cereal'; for pkg in a/armadillo/libarmadillo-dev_10.1.2+dfsg-6+b1 b/boost1.74/libboost1.74-dev_1.74.0-9; do curl -fsSL "https://deb.debian.org/debian/pool/main/${pkg}_amd64.deb" -o pkg.deb; ar p pkg.deb data.tar.xz | tar -C inc -xJ --strip-components=3 ./usr/include; done; g++ -std=c++17 -Iinc -DMLPACK_EXPORT= -DARMA_DONT_USE_WRAPPER -DARMA_DONT_USE_SUPERLU mlpack-batch-norm.cpp inc/mlpack/core/util/{log,prefixedoutstream,singletons}.cpp -o check; ./check)
// (set -eo pipefail; mkdir -p inc; curl -fsSL "https://codeload.github.com/mlpack/mlpack/tar.gz/7cf46880009f2f9fe882df15bf341f9d832f2949" | tar -C inc -xz --strip-components=2 --wildcards '*/src/mlpack'; touch inc/mlpack/{mlpack_export.hpp,core/util/arma_config.hpp}; curl -fsSL https://codeload.github.com/USCiLab/cereal/tar.gz/refs/tags/v1.3.0 | tar -C inc -xz --strip-components=2 --wildcards '*/include/cereal'; for pkg in a/armadillo/libarmadillo-dev_10.1.2+dfsg-6+b1 b/boost1.74/libboost1.74-dev_1.74.0-9; do curl -fsSL "https://deb.debian.org/debian/pool/main/${pkg}_amd64.deb" -o pkg.deb; ar p pkg.deb data.tar.xz | tar -C inc -xJ --strip-components=3 ./usr/include; done; g++ -std=c++17 -Iinc -DMLPACK_EXPORT= -DARMA_DONT_USE_WRAPPER -DARMA_DONT_USE_SUPERLU mlpack-batch-norm.cpp inc/mlpack/core/util/{log,prefixedoutstream,singletons}.cpp -o check; ./check)
#include <mlpack/methods/ann/layer/batch_norm.hpp>
int main() {
    for (double shift : {3.0, -1.25, 0.0}) {
        mlpack::ann::BatchNorm<> layer(1), restored;
        layer.Reset(); layer.Parameters()(1) = shift;
        std::stringstream buffer;
        arma::mat weights, x(1, 1, arma::fill::zeros), y;
        { cereal::BinaryOutputArchive save(buffer); save(layer.Parameters(), layer); }
        { cereal::BinaryInputArchive load(buffer); load(weights, restored); }
        restored.Parameters() = weights;
        restored.Reset();
        restored.Deterministic() = true;
        restored.Forward(x, y);
        // For the first shift, input and mean are zero, so (0 - 0) / sqrt(1 + 1e-8) + 3 = 3.
        if (y(0) != shift) {
            std::cerr << "Got " << y(0) << ", expected " << shift << '\n';
            return 1;
        }
    }
}
