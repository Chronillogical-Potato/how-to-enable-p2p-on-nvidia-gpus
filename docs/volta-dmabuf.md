# VRAMShare: memory sharing between a Tesla V100 and a GeForce card: moved

This page moved to its own repository on 2026-11-25, with its history:
**[vramshare/docs/volta-dmabuf.md](https://github.com/Cinderella-Man/vramshare/blob/main/docs/volta-dmabuf.md)**.

VRAMShare is memory sharing through a dma-buf (one opt-in option in `nvidia-drm`; Vulkan programs, and NCCL programs through its NCCL fork), not CUDA P2P,
so it now lives apart from this P2P guide: [Cinderella-Man/vramshare](https://github.com/Cinderella-Man/vramshare).

Use it where P2P is not possible: [which cases](../README.md#when-p2p-is-not-possible-vramshare).
