# Windows prerequisite

The llama.cpp Windows CPU build requires Microsoft's Visual C++ x64 runtime. It is already present on the laptop used for the measurements. The launcher checks for the required runtime DLLs and gives a clear error if they are missing.

On a Windows 10/11 x64 machine without it, install the official Microsoft package before starting CampusDesk:

https://aka.ms/vs/17/release/vc_redist.x64.exe

Microsoft's deployment guidance:

https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files?view=msvc-170

System DLLs have not been copied from the development computer into this package. Python's own original runtime files and licence remain in its portable runtime folder. Installation of the Microsoft prerequisite may require the laptop owner's approval.
