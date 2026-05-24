# Contributing to OpenFrAIme

Thank you for your interest in improving OpenFrAIme! We welcome contributions of all kinds.

## How to Contribute

1. **Bug Reports & Feature Requests**: Open an issue on GitHub describing the problem or the desired feature.
2. **Code Contributions**: 
   - Fork the repository.
   - Create a new branch for your feature or fix.
   - Ensure your code follows the project's naming conventions and structure.
   - Submit a Pull Request with a clear description of your changes.
3. **Documentation**: Improvements to the `README.md` or technical guides are always appreciated.

## Development Guidelines

- **Identity Awareness**: All new components must respect the `KBConfig` / `paths.py` discovery chain to maintain multi-instance compatibility.
- **CLI Integration**: New commands should be implemented as standalone scripts in `lib/cli/` and registered/handled by the dispatcher.
- **Testing**: Please provide a test script or a set of reproduction steps for any bug fixes.

## Support

If you have questions, feel free to open an issue or contact the project maintainers.
