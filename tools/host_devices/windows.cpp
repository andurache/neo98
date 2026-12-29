// SPDX-License-Identifier: GPL-2.0-or-later
// Initial Windows host-device backend. Optional host integrations are
// deliberately reported as unavailable until their Win32 implementations
// are added; SDL input remains available through the shared service.
#include "platform.h"

namespace HostDeviceService
{
namespace
{
class Windows final : public Platform
{
public:
    void Refresh(AH_Status &out, std::map<unsigned, Medium> &media) override
    {
        (void)media;
        // The common service initializes the ABI version and merges SDL
        // joystick state. An empty inventory is safer than advertising
        // devices that this backend cannot yet operate.
        out.features = 0;
        out.devices = 0;
        out.networks = 0;
        out.media = 0;
        out.camera_id = 0;
    }

    unsigned Action(const AH_Request &, std::string &message) override
    {
        message = "This host-device feature is not implemented on Windows yet.";
        return 50; // ERROR_NOT_SUPPORTED
    }

    unsigned Mount(unsigned, std::string &, std::string &message) override
    {
        message = "Removable-media mounting is not implemented on Windows yet.";
        return 50;
    }

    unsigned Eject(unsigned, std::string &message) override
    {
        message = "Removable-media ejection is not implemented on Windows yet.";
        return 50;
    }

    void CameraTick(AH_Frame &frame) override
    {
        frame.bytes = 0;
        frame.sequence = 0;
    }
};
}

std::unique_ptr<Platform> MakePlatform()
{
    return std::make_unique<Windows>();
}

void RequestPermission(unsigned)
{
    // Windows permission prompts are managed by the operating system.
}
}
