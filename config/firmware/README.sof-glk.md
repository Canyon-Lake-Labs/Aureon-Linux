# Intel Gemini Lake SOF firmware link

Debian's `firmware-sof-signed` package ships the Gemini Lake topology files and
the community `sof-apl.ri`, but not the `sof-glk.ri` compatibility name. Upstream
`sof-bin` publishes `intel/sof/community/sof-glk.ri` as a symlink to
`sof-apl.ri`; the kernel requests the Gemini Lake name on GLK devices.

The ISO build creates that symlink only when the Debian-provided
`community/sof-apl.ri` exists. No upstream binary is copied or redistributed.
The `firmware-sof-signed` package remains the source of the firmware and
topology files, and `alsa-ucm-conf` supplies the userspace profiles.

This is a packaging fix, not a claim that every Gemini Lake Chromebook's audio
codec is supported. The exact codec, topology and UCM profile still have to be
verified on the physical machine.
