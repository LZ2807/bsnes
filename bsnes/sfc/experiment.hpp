#pragma once

#include <cstdint>

namespace Experiment {

    inline int64_t synchronizationSlack = 4;

    inline uint64_t cpuToPpuChecks = 0;
    inline uint64_t cpuToPpuSyncs = 0;

    inline uint64_t measurementFrames = 0;
    inline constexpr uint64_t sampleFrames = 600;
    inline uint64_t frameCounter = 0;
    inline constexpr uint64_t captureStart  = 1000;
    inline constexpr uint64_t captureEnd = 1100;
    inline bool captureEnabled = true;
}