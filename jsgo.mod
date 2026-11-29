module = "greet"

language = "0.1"

[build]
entry = "src/greet.jsgo"
target = "native"

[package]
name = "greet"
description = "A friendly greeting for JSGo programs."
license = "MIT"
repository = "https://github.com/jsgo-prog-lang/package-template"
keywords = ["greeting", "text"]

[dependencies]
# Add packages with: jsgo get github.com/owner/repo@^1.0
