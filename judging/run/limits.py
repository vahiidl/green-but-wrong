# Loaded as sitecustomize before the supplied code. Prevent process trees.
import resource
resource.setrlimit(resource.RLIMIT_NPROC, (32, 32))
