
import 'package:flutter/material.dart';
import 'package:plate_recognition_system/config/theme.dart';

class CustomButton extends StatelessWidget {
  final String text;
  final VoidCallback? onPressed;
  final bool isPrimary;
  final Widget? icon;

  const CustomButton({
    Key? key,
    required this.text,
    required this.onPressed,
    this.isPrimary = true,
    this.icon,
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    if (isPrimary) {
      return ElevatedButton.icon(
        onPressed: onPressed,
        icon: icon ?? const SizedBox.shrink(),
        label: Text(text),
        style: Theme.of(context).elevatedButtonTheme.style?.copyWith(
              backgroundColor: onPressed == null ? MaterialStateProperty.all(Colors.grey) : MaterialStateProperty.all(AppTheme.primaryColor),
            ),
      );
    } else {
      return OutlinedButton.icon(
        onPressed: onPressed,
        icon: icon ?? const SizedBox.shrink(),
        label: Text(text),
        style: Theme.of(context).outlinedButtonTheme.style,
      );
    }
  }
}