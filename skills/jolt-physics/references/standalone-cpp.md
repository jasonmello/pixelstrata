# Jolt as a standalone C++ library

Source of truth: [HelloWorld.cpp](https://github.com/jrouwe/JoltPhysics/blob/master/HelloWorld/HelloWorld.cpp),
[Build/README.md](https://github.com/jrouwe/JoltPhysics/blob/master/Build/README.md) and the
[docs](https://jrouwe.github.io/JoltPhysics/). Check them against the version you pin.

## CMake (C++17)

```cmake
include(FetchContent)
FetchContent_Declare(JoltPhysics
  GIT_REPOSITORY https://github.com/jrouwe/JoltPhysics
  GIT_TAG v5.6.0
  SOURCE_SUBDIR Build)
FetchContent_MakeAvailable(JoltPhysics)
set(CMAKE_CXX_STANDARD 17)
# Jolt builds with LTO on by default; match it, or GCC fails to link libJolt.a
set(CMAKE_INTERPROCEDURAL_OPTIMIZATION ON)
target_include_directories(game PUBLIC ${JoltPhysics_SOURCE_DIR}/..)
target_link_libraries(game Jolt)
```

Options: `CROSS_PLATFORM_DETERMINISTIC`, `DOUBLE_PRECISION`, `OBJECT_LAYER_BITS` (16/32/64),
`USE_SSE4_1` / `USE_AVX2` and the like, `INTERPROCEDURAL_OPTIMIZATION`, `JPH_BUILD_SHARED_LIBS`.
**Your app must compile with the same `JPH_` defines as the library.** `RegisterTypes()` aborts on
a mismatch. Include `<Jolt/Jolt.h>` before any other Jolt header.

## Lifecycle skeleton

```cpp
#include <Jolt/Jolt.h>
#include <Jolt/RegisterTypes.h>
#include <Jolt/Core/Factory.h>
#include <Jolt/Core/TempAllocator.h>
#include <Jolt/Core/JobSystemThreadPool.h>
#include <Jolt/Physics/PhysicsSystem.h>
#include <Jolt/Physics/Collision/Shape/BoxShape.h>
#include <Jolt/Physics/Collision/Shape/SphereShape.h>
#include <Jolt/Physics/Body/BodyCreationSettings.h>
#include <algorithm>
#include <thread>
using namespace JPH;

namespace Layers { constexpr ObjectLayer NON_MOVING = 0, MOVING = 1, COUNT = 2; }
namespace BPLayers { constexpr BroadPhaseLayer NON_MOVING(0), MOVING(1); constexpr uint COUNT = 2; }

class ObjectPairFilter final : public ObjectLayerPairFilter {
public:
  bool ShouldCollide(ObjectLayer a, ObjectLayer b) const override {
    return a == Layers::MOVING || b == Layers::MOVING;  // statics never test statics
  }
};
class BPLayerMap final : public BroadPhaseLayerInterface {
public:
  uint GetNumBroadPhaseLayers() const override { return BPLayers::COUNT; }
  BroadPhaseLayer GetBroadPhaseLayer(ObjectLayer l) const override {
    return l == Layers::NON_MOVING ? BPLayers::NON_MOVING : BPLayers::MOVING;
  }
#if defined(JPH_EXTERNAL_PROFILE) || defined(JPH_PROFILE_ENABLED)
  const char* GetBroadPhaseLayerName(BroadPhaseLayer l) const override { return l == BPLayers::MOVING ? "MOVING" : "NON_MOVING"; }
#endif
};
class ObjVsBPFilter final : public ObjectVsBroadPhaseLayerFilter {
public:
  bool ShouldCollide(ObjectLayer l, BroadPhaseLayer bp) const override {
    return l == Layers::MOVING || bp == BPLayers::MOVING;
  }
};

int main() {
  RegisterDefaultAllocator();
  Factory::sInstance = new Factory();
  RegisterTypes();

  TempAllocatorImpl temp(10 * 1024 * 1024);
  JobSystemThreadPool jobs(cMaxPhysicsJobs, cMaxPhysicsBarriers,
                           std::max(1, int(std::thread::hardware_concurrency()) - 1));

  // These must outlive the PhysicsSystem.
  BPLayerMap bpMap; ObjVsBPFilter objVsBp; ObjectPairFilter objVsObj;
  PhysicsSystem physics;
  physics.Init(/*maxBodies*/ 65536, /*bodyMutexes*/ 0, /*maxBodyPairs*/ 65536,
               /*maxContactConstraints*/ 10240, bpMap, objVsBp, objVsObj);

  BodyInterface& bi = physics.GetBodyInterface();
  BodyID floor = bi.CreateAndAddBody(
      BodyCreationSettings(new BoxShape(Vec3(100, 1, 100)), RVec3(0, -1, 0), Quat::sIdentity(),
                           EMotionType::Static, Layers::NON_MOVING), EActivation::DontActivate);
  BodyID ball = bi.CreateAndAddBody(
      BodyCreationSettings(new SphereShape(0.5f), RVec3(0, 2, 0), Quat::sIdentity(),
                           EMotionType::Dynamic, Layers::MOVING), EActivation::Activate);

  physics.OptimizeBroadPhase();               // once, after loading
  for (int i = 0; i < 600 && bi.IsActive(ball); ++i)
    physics.Update(1.0f / 60.0f, 1, &temp, &jobs);

  bi.RemoveBody(ball); bi.DestroyBody(ball);
  bi.RemoveBody(floor); bi.DestroyBody(floor);
  UnregisterTypes();
  delete Factory::sInstance; Factory::sInstance = nullptr;
}
```

The demo in HelloWorld uses 1024 for every limit. Size them for the real game.

## Threading rules

- `GetBodyInterface()` locks; `GetBodyInterfaceNoLock()` doesn't. On worker threads use
  `BodyLockRead` / `BodyLockWrite` and check `Succeeded()`.
- No body access from outside during `Update()`. `ContactListener` and `BodyActivationListener`
  run on job threads, must be thread-safe, and should only read. Step listeners may read and
  write bodies but not add or remove them.
- Wake bodies through `BodyInterface::SetLinearVelocity` (`Body::SetLinearVelocity` doesn't
  wake). After removing a support, call `ActivateBodiesInAABox`.

## Feature notes

- **Shapes**: build via `*ShapeSettings::Create()`, ref-counted (`Ref`/`RefConst`), shareable.
  Prefer primitives. Cylinders are the least stable. Dynamic mesh shapes need explicit mass and
  inertia. Static sensors are the cheapest triggers.
- **Vehicles**: `VehicleConstraint`. Set the up axis in its settings if gravity or up changes.
- **Ragdolls**: `RagdollSettings`, keyed to animation or motor-driven to a pose.
- **Soft bodies**: `SoftBodySharedSettings` + `CreateAndAddSoftBody`. No soft-vs-soft collision,
  no constraints, no buoyancy, and `AddImpulse`/`SetLinearVelocity` do nothing.

## Determinism and precision

- `CROSS_PLATFORM_DETERMINISTIC` (~8% slower): same binary inputs, same API call order, same
  defines. Compile with `-ffp-model=precise -ffp-contract=off`. Use Jolt's `Sin`, `Cos`,
  `QuickSort` and `Hash`. Query-result, callback and `GetActiveBodies` order is still not
  deterministic. `SaveState`/`RestoreState` supports rollback netcode, as long as no bodies or
  constraints were added or removed in between.
- `DOUBLE_PRECISION` (`JPH_DOUBLE_PRECISION`, 5–10% slower): positions become `RVec3`, fine at
  thousands of km. Queries take a base offset.

*The skeleton above is adapted from Jolt's [HelloWorld.cpp](https://github.com/jrouwe/JoltPhysics/blob/master/HelloWorld/HelloWorld.cpp) (CC0-1.0, public domain, © 2025 Jorrit Rouwe).*
