use std::fs;
use std::io::ErrorKind;
use std::path::{Component, Path, PathBuf};

use super::Result;

/// Check every component, including 'build' itself, before creating
/// missing directories. A parent is never an output component.
pub fn directory(root: &Path, path: &Path) -> Result<PathBuf> {
    let dest = root.join(path);
    let relative = dest
        .strip_prefix(root.join("build"))
        .map_err(|_| format!("output outside build/: {}", dest.display()))?;
    if relative.as_os_str().is_empty()
        || relative
            .components()
            .any(|c| !matches!(c, Component::Normal(_)))
    {
        return Err(format!("invalid output directory: {}", dest.display()).into());
    }
    let mut dir = root.to_owned();
    for component in dest.strip_prefix(root)? {
        dir.push(component);
        match dir.symlink_metadata() {
            Ok(meta) if meta.is_dir() => {}
            Ok(_) => return Err(format!("symlink or non-directory: {}", dir.display()).into()),
            Err(e) if e.kind() == ErrorKind::NotFound => fs::create_dir(&dir)?,
            Err(e) => return Err(e.into()),
        }
    }
    Ok(dir)
}

pub fn inspect(path: &Path) -> Result<()> {
    let meta = path.symlink_metadata()?;
    if meta.is_dir() {
        for item in fs::read_dir(path)? {
            inspect(&item?.path())?;
        }
    } else if !meta.is_file() {
        return Err(format!("symlink or special output: {}", path.display()).into());
    }
    Ok(())
}

/// A custom OUT must not turn a task into a recursive removal of an
/// unrelated directory. Check all entries before clearing any old product.
pub fn fresh(root: &Path, path: &Path, owned: &[&str]) -> Result<PathBuf> {
    let dir = directory(root, path)?;
    let entries = fs::read_dir(&dir)?.collect::<std::io::Result<Vec<_>>>()?;
    for entry in &entries {
        if !owned.iter().any(|name| entry.file_name() == *name) {
            return Err(format!("unexpected file in output: {}", entry.path().display()).into());
        }
        inspect(&entry.path())?;
    }
    for entry in entries {
        if entry.file_type()?.is_dir() {
            fs::remove_dir_all(entry.path())?;
        } else {
            fs::remove_file(entry.path())?;
        }
    }
    Ok(dir)
}

pub fn compare(file: &Path, golden: &Path) -> Result<()> {
    for path in [file, golden] {
        if !path.symlink_metadata().is_ok_and(|meta| meta.is_file()) || path.canonicalize()? != path
        {
            return Err(format!("expected a regular file: {}", path.display()).into());
        }
    }
    if fs::read(file)? != fs::read(golden)? {
        return Err(format!("{} differs from {}", file.display(), golden.display()).into());
    }
    Ok(())
}
